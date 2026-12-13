# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 The ZeroNode authors
"""QR codes (pure Python: byte mode, level M, versions 1–10), PNG output and ZeroNode safety codes."""

from __future__ import annotations

import hashlib
import struct
import zlib
from typing import Optional

# ---------------------------------------------------------------------------
# QR codes (pure Python: byte mode, error correction level M, versions 1–10) and safety codes
# ---------------------------------------------------------------------------
# Per version, level M: (EC codewords per block, [(blocks, data codewords per block), …])
_QR_M_BLOCKS = {
    1: (10, [(1, 16)]), 2: (16, [(1, 28)]), 3: (26, [(1, 44)]), 4: (18, [(2, 32)]), 5: (24, [(2, 43)]),
    6: (16, [(4, 27)]), 7: (18, [(4, 31)]), 8: (22, [(2, 38), (2, 39)]), 9: (22, [(3, 36), (2, 37)]),
    10: (26, [(4, 43), (1, 44)]),
}
_QR_ALIGN = {1: [], 2: [6, 18], 3: [6, 22], 4: [6, 26], 5: [6, 30], 6: [6, 34], 7: [6, 22, 38], 8: [6, 24, 42],
             9: [6, 26, 46], 10: [6, 28, 50]}


def _gf_mul(x: int, y: int) -> int:
    z = 0
    for i in reversed(range(8)):
        z = (z << 1) ^ ((z >> 7) * 0x11D)
        z ^= ((y >> i) & 1) * x
    return z


def qr_rs_ecc(data: list[int], degree: int) -> list[int]:
    """Reed–Solomon error-correction codewords (generator over GF(256), poly 0x11D)."""
    divisor = [0] * (degree - 1) + [1]
    root = 1
    for _ in range(degree):
        for j in range(degree):
            divisor[j] = _gf_mul(divisor[j], root)
            if j + 1 < degree:
                divisor[j] ^= divisor[j + 1]
        root = _gf_mul(root, 0x02)
    result = [0] * degree
    for byte in data:
        factor = byte ^ result.pop(0)
        result.append(0)
        for i, coef in enumerate(divisor):
            result[i] ^= _gf_mul(coef, factor)
    return result


def qr_format_bits(mask: int) -> int:
    """15-bit format information for level M (bits 00) and *mask*."""
    data = (0 << 3) | mask
    rem = data
    for _ in range(10):
        rem = (rem << 1) ^ ((rem >> 9) * 0x537)
    return ((data << 10) | rem) ^ 0x5412


def qr_version_bits(version: int) -> int:
    rem = version
    for _ in range(12):
        rem = (rem << 1) ^ ((rem >> 11) * 0x1F25)
    return (version << 12) | rem


def qr_encode(text: str) -> list[list[bool]]:
    """Encode *text* (UTF-8 bytes) as a QR code; returns rows of booleans (True = dark)."""
    payload = text.encode("utf-8")
    for version in range(1, 11):
        ec_len, groups = _QR_M_BLOCKS[version]
        capacity = sum(n * k for n, k in groups)
        count_bits = 8 if version < 10 else 16
        if 4 + count_bits + 8 * len(payload) <= capacity * 8:
            break
    else:
        raise ValueError("too long for a QR code (max ~210 bytes)")
    bits: list[int] = [0, 1, 0, 0] + [(len(payload) >> i) & 1 for i in reversed(range(count_bits))]
    for byte in payload:
        bits += [(byte >> i) & 1 for i in reversed(range(8))]
    bits += [0] * min(4, capacity * 8 - len(bits))
    bits += [0] * (-len(bits) % 8)
    data = [int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8)]
    pad = 0
    while len(data) < capacity:
        data.append((0xEC, 0x11)[pad % 2])
        pad += 1
    blocks, pos = [], 0
    for count, size in groups:
        for _ in range(count):
            blocks.append(data[pos:pos + size])
            pos += size
    eccs = [qr_rs_ecc(b, ec_len) for b in blocks]
    codewords = [b[i] for i in range(max(len(b) for b in blocks)) for b in blocks if i < len(b)]
    codewords += [e[i] for i in range(ec_len) for e in eccs]

    size = 17 + 4 * version
    grid = [[False] * size for _ in range(size)]
    func = [[False] * size for _ in range(size)]

    def put(x: int, y: int, dark: bool) -> None:
        grid[y][x], func[y][x] = dark, True

    for i in range(size):  # timing patterns
        put(6, i, i % 2 == 0)
        put(i, 6, i % 2 == 0)
    for cx, cy in ((3, 3), (size - 4, 3), (3, size - 4)):  # finder patterns + separators
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                x, y = cx + dx, cy + dy
                if 0 <= x < size and 0 <= y < size:
                    put(x, y, max(abs(dx), abs(dy)) not in (2, 4))
    align = _QR_ALIGN[version]
    for i, ax in enumerate(align):
        for j, ay in enumerate(align):
            if (i == 0 and j == 0) or (i == 0 and j == len(align) - 1) or (i == len(align) - 1 and j == 0):
                continue
            for dy in range(-2, 3):
                for dx in range(-2, 3):
                    put(ax + dx, ay + dy, max(abs(dx), abs(dy)) != 1)

    def draw_format(mask: int) -> None:
        f = qr_format_bits(mask)
        bit = lambda i: (f >> i) & 1 == 1  # noqa: E731
        for i in range(6):
            put(8, i, bit(i))
        put(8, 7, bit(6))
        put(8, 8, bit(7))
        put(7, 8, bit(8))
        for i in range(9, 15):
            put(14 - i, 8, bit(i))
        for i in range(8):
            put(size - 1 - i, 8, bit(i))
        for i in range(8, 15):
            put(8, size - 15 + i, bit(i))
        put(8, size - 8, True)

    draw_format(0)  # reserve the format areas
    if version >= 7:
        v = qr_version_bits(version)
        for i in range(18):
            dark = (v >> i) & 1 == 1
            a, b = size - 11 + i % 3, i // 3
            put(a, b, dark)
            put(b, a, dark)
    i = 0
    total = len(codewords) * 8
    right = size - 1
    while right >= 1:
        if right == 6:
            right = 5
        for vert in range(size):
            for j in range(2):
                x = right - j
                upward = ((right + 1) & 2) == 0
                y = size - 1 - vert if upward else vert
                if not func[y][x] and i < total:
                    grid[y][x] = (codewords[i >> 3] >> (7 - (i & 7))) & 1 == 1
                    i += 1
        right -= 2

    masks = (lambda x, y: (x + y) % 2 == 0, lambda x, y: y % 2 == 0, lambda x, y: x % 3 == 0,
             lambda x, y: (x + y) % 3 == 0, lambda x, y: (x // 3 + y // 2) % 2 == 0,
             lambda x, y: x * y % 2 + x * y % 3 == 0, lambda x, y: (x * y % 2 + x * y % 3) % 2 == 0,
             lambda x, y: ((x + y) % 2 + x * y % 3) % 2 == 0)

    def penalty(g: list[list[bool]]) -> int:
        score = 0
        for line in g + [list(col) for col in zip(*g)]:
            run = 1
            for k in range(1, size + 1):
                if k < size and line[k] == line[k - 1]:
                    run += 1
                else:
                    score += run - 2 if run >= 5 else 0
                    run = 1
            text_line = "".join("1" if c else "0" for c in line)
            score += 40 * (text_line.count("10111010000") + text_line.count("00001011101"))
        score += 3 * sum(1 for y in range(size - 1) for x in range(size - 1)
                         if g[y][x] == g[y][x + 1] == g[y + 1][x] == g[y + 1][x + 1])
        dark = sum(sum(row) for row in g)
        score += 10 * (abs(dark * 20 - size * size * 10) // (size * size))
        return score

    best: Optional[list[list[bool]]] = None
    best_score = 0
    for mask, rule in enumerate(masks):
        candidate = [[grid[y][x] ^ (not func[y][x] and rule(x, y)) for x in range(size)] for y in range(size)]
        saved = [row[:] for row in grid]
        grid[:] = candidate
        draw_format(mask)
        candidate = [row[:] for row in grid]
        grid[:] = saved
        score = penalty(candidate)
        if best is None or score < best_score:
            best, best_score = candidate, score
    return best  # type: ignore[return-value]


def png_from_bitmap(rows: list[list[bool]], scale: int = 6, border: int = 4) -> bytes:
    """Black-on-white PNG of a 1-bit matrix (stdlib only)."""
    size = (len(rows) + 2 * border) * scale
    raw = bytearray()
    for y in range(size):
        raw.append(0)
        my = y // scale - border
        for x in range(size):
            mx = x // scale - border
            dark = 0 <= my < len(rows) and 0 <= mx < len(rows) and rows[my][mx]
            raw.append(0 if dark else 255)

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", size, size, 8, 0, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def safety_code(node_a: str, node_b: str) -> str:
    """The same 60 digits on both sides — derived from both (self-certifying) node ids."""
    digest = hashlib.sha256(b"zn-safety-v1|" + "|".join(sorted((node_a, node_b))).encode("ascii")).digest()
    digits = "".join(f"{int.from_bytes(digest[i:i + 5], 'big') % 100000:05d}" for i in range(0, 30, 5))
    digest2 = hashlib.sha256(digest).digest()
    digits += "".join(f"{int.from_bytes(digest2[i:i + 5], 'big') % 100000:05d}" for i in range(0, 30, 5))
    return " ".join(digits[i:i + 5] for i in range(0, 60, 5))
