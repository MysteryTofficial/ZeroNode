# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 The ZeroNode authors
"""Safe previews (WAV waveform, PDF summary) and voice messages — stdlib only, optional extras."""

from __future__ import annotations

import contextlib
import re
import shutil
import struct
import subprocess
import sys
import threading
import time
import zlib
from pathlib import Path
from typing import Any, Optional

# ---------------------------------------------------------------------------
# Safe previews for more types (audio waveform, PDF), voice messages
# ---------------------------------------------------------------------------
MEDIA_PREVIEW_MAX = 64 * 1024 * 1024
VOICE_MAX_S = 300


def png_from_rows(rows: list[list[bool]], dark: tuple[int, int, int] = (0, 0, 0),
                  light: tuple[int, int, int] = (255, 255, 255)) -> bytes:
    """RGB PNG of a rectangular 1-bit image (stdlib only)."""
    height, width = len(rows), len(rows[0]) if rows else 0
    raw = bytearray()
    for row in rows:
        raw.append(0)
        for cell in row:
            raw += bytes(dark if cell else light)

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def wav_info(path: Path) -> Optional[dict[str, Any]]:
    import wave
    try:
        with wave.open(str(path), "rb") as handle:
            frames, rate = handle.getnframes(), handle.getframerate()
            return {"channels": handle.getnchannels(), "rate": rate, "width": handle.getsampwidth(),
                    "seconds": frames / float(rate or 1)}
    except (wave.Error, OSError, EOFError):
        return None


def wav_waveform_png(path: Path, width: int = 720, height: int = 120) -> Optional[bytes]:
    """A waveform picture of a WAV recording (no audio decoder beyond the stdlib)."""
    import wave
    try:
        with wave.open(str(path), "rb") as handle:
            channels, sampwidth, frames = handle.getnchannels(), handle.getsampwidth(), handle.getnframes()
            if sampwidth not in (1, 2) or frames == 0:
                return None
            data = handle.readframes(min(frames, 48000 * 600))
    except (wave.Error, OSError, EOFError):
        return None
    step = sampwidth * channels
    count = len(data) // step
    peaks = []
    per_col = max(1, count // width)
    for col in range(min(width, count)):
        start = col * per_col * step
        chunk = data[start:start + per_col * step:step]
        if sampwidth == 2:
            values = [abs(int.from_bytes(data[start + i * step:start + i * step + 2], "little", signed=True))
                      for i in range(0, per_col, max(1, per_col // 64))]
            peak = max(values or [0]) / 32768
        else:
            peak = max((abs(b - 128) for b in chunk), default=0) / 128
        peaks.append(peak)
    mid = height // 2
    rows = [[False] * len(peaks) for _ in range(height)]
    for x, peak in enumerate(peaks):
        reach = max(1, int(peak * (mid - 2)))
        for y in range(mid - reach, mid + reach + 1):
            rows[y][x] = True
    return png_from_rows(rows, dark=(91, 141, 239), light=(23, 26, 34))


def pdf_summary(path: Path) -> dict[str, Any]:
    """What a PDF contains, read as bytes only (no PDF engine runs): pages, title, risky features."""
    data = path.read_bytes()[:MEDIA_PREVIEW_MAX]
    title = re.search(rb"/Title\s*\(([^)]{0,200})\)", data)
    return {
        "pages": len(re.findall(rb"/Type\s*/Page(?![s\w])", data)),
        "title": title.group(1).decode("latin-1", "replace") if title else "",
        "javascript": bool(re.search(rb"/(JS|JavaScript)\b", data)),
        "launch": bool(re.search(rb"/(Launch|SubmitForm|ImportData)\b", data)),
        "embedded": bool(re.search(rb"/EmbeddedFile\b", data)),
        "encrypted": b"/Encrypt" in data,
    }


def pdf_first_page_png(path: Path) -> Optional[bytes]:
    """First page as a picture — only if the optional PyMuPDF is installed (scripts never run)."""
    try:
        import fitz  # PyMuPDF
    except ImportError:
        return None
    try:
        with fitz.open(str(path)) as doc:
            if doc.needs_pass or doc.page_count == 0:
                return None
            return doc[0].get_pixmap(dpi=80).tobytes("png")
    except Exception:  # noqa: BLE001
        return None


def play_audio(path: Path) -> bool:
    """Play a WAV file with what the system already has (no network, no extra package needed)."""
    try:
        if sys.platform == "win32":
            import winsound
            threading.Thread(target=winsound.PlaySound, args=(str(path), winsound.SND_FILENAME), daemon=True).start()
            return True
        player = ["afplay"] if sys.platform == "darwin" else next(
            ([p] for p in ("paplay", "aplay", "pw-play") if shutil.which(p)), None)
        if player is None:
            return False
        subprocess.Popen(player + [str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except Exception:  # noqa: BLE001
        return False


class VoiceRecorder:
    """Record a voice message to WAV: the optional 'sounddevice' package, or 'arecord' on Linux."""

    def __init__(self) -> None:
        self.path: Optional[Path] = None
        self._proc: Optional[subprocess.Popen] = None
        self._stream: Any = None
        self._frames: list[bytes] = []
        self.started = 0.0

    @staticmethod
    def available() -> str:
        try:
            import sounddevice  # noqa: F401
            return "sounddevice"
        except Exception:  # noqa: BLE001
            pass
        return "arecord" if sys.platform.startswith("linux") and shutil.which("arecord") else ""

    def start(self, path: Path) -> None:
        backend = self.available()
        if not backend:
            raise RuntimeError("recording needs the 'sounddevice' package (pip install sounddevice)"
                               + (" or 'arecord' (alsa-utils)" if sys.platform.startswith("linux") else ""))
        self.path, self.started, self._frames = path, time.monotonic(), []
        if backend == "arecord":
            self._proc = subprocess.Popen(["arecord", "-q", "-f", "S16_LE", "-r", "16000", "-c", "1",
                                           "-d", str(VOICE_MAX_S), str(path)], stdout=subprocess.DEVNULL,
                                          stderr=subprocess.DEVNULL)
            return
        import sounddevice
        self._stream = sounddevice.RawInputStream(samplerate=16000, channels=1, dtype="int16",
                                                  callback=lambda data, *_a: self._frames.append(bytes(data)))
        self._stream.start()

    def stop(self) -> Optional[Path]:
        if self._proc is not None:
            self._proc.terminate()
            with contextlib.suppress(Exception):
                self._proc.wait(timeout=3)
            self._proc = None
        elif self._stream is not None:
            import wave
            self._stream.stop()
            self._stream.close()
            self._stream = None
            with wave.open(str(self.path), "wb") as handle:
                handle.setnchannels(1)
                handle.setsampwidth(2)
                handle.setframerate(16000)
                handle.writeframes(b"".join(self._frames))
        path, self.path = self.path, None
        return path if path is not None and path.is_file() and path.stat().st_size > 44 else None


def is_voice_attachment(attach: dict[str, Any]) -> bool:
    return str(attach.get("name", "")).startswith("voice-") and str(attach.get("name", "")).endswith(".wav")
