# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 The ZeroNode authors
"""Drop links: send a file to someone without ZeroNode (and let them send one back).

They open ``http://<a throwaway onion>/drop/<token>`` in Tor Browser. This small web server listens on 127.0.0.1
only; each drop link gets its own onion service pointing at it, so nobody can link a drop to your ZeroNode address.
The pages have no scripts, load nothing from anywhere else and send no referrer. Stdlib only.
"""

from __future__ import annotations

import asyncio
import contextlib
import hashlib
import hmac
import html
import os
import re
import secrets
import time
from pathlib import Path
from typing import Any, Callable, Optional
from urllib.parse import parse_qs, quote

DROP_BACK_MAX = 2 * 1024 ** 3        # files sent back: at most 2 GB each
DROP_PASSWORD_TRIES = 5              # wrong passwords per drop link per 10 minutes
DROP_EXPIRY_CHOICES = ((3600, "1 hour"), (86400, "1 day"), (7 * 86400, "7 days"))
DROP_DOWNLOAD_CHOICES = ((1, "1 (then it stops)"), (5, "5"), (-1, "unlimited"))
_CSP = ("default-src 'none'; style-src 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
_TOKEN_RE = re.compile(r"[A-Za-z0-9_-]{16,64}")


def hash_drop_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=bytes.fromhex(salt), n=2 ** 14, r=8, p=1, dklen=32)
    return f"scrypt${salt}${digest.hex()}"


def check_drop_password(password: str, stored: str) -> bool:
    try:
        _kind, salt, want = stored.split("$")
        got = hashlib.scrypt(password.encode("utf-8"), salt=bytes.fromhex(salt), n=2 ** 14, r=8, p=1, dklen=32)
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(got.hex(), want)


def drop_is_open(drop: dict[str, Any], now: Optional[float] = None) -> bool:
    """Still working: not expired, not stopped, downloads left (or files may still come back)."""
    now = time.time() if now is None else now
    if drop.get("stopped") or float(drop.get("expires", 0)) <= now:
        return False
    if drop.get("path") and int(drop.get("max", -1)) >= 0 and int(drop.get("count", 0)) >= int(drop["max"]):
        return bool(drop.get("back"))  # the downloads are used up, but they may still send something back
    return True


def _fmt_bytes(n: float) -> str:
    for unit in ("bytes", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "bytes" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} GB"


def _left(expires: float) -> str:
    seconds = max(0, int(expires - time.time()))
    if seconds >= 86400:
        return f"{seconds // 86400} day(s)"
    if seconds >= 3600:
        return f"{seconds // 3600} h"
    return f"{max(1, seconds // 60)} min"


def drop_page(drop: dict[str, Any], key: str = "", message: str = "", ask_password: bool = False) -> str:
    """What the other person sees in Tor Browser (no scripts, nothing loaded from elsewhere)."""
    esc = html.escape
    who = esc(drop.get("sender") or "Someone")
    token = esc(drop["token"])
    parts = [f'<p class="top"><b>ZeroNode drop</b><span>expires in {esc(_left(float(drop["expires"])))}</span></p>']
    if message:
        parts.append(f'<p class="note">{esc(message)}</p>')
    if ask_password:
        parts.append(f"<h1>{who} sent you a link</h1><p>It's protected with a password — they told it to you another way."
                     f'</p><form method="post" action="/drop/{token}/unlock"><input type="password" name="password" '
                     'autofocus required aria-label="Password"> <button>Open</button></form>')
    else:
        keyq = f"?k={quote(key)}" if key else ""
        if drop.get("path"):
            used_up = int(drop.get("max", -1)) >= 0 and int(drop.get("count", 0)) >= int(drop["max"])
            parts.append(f"<h1>{who} sent you a file</h1><p>It comes straight from {who}'s computer through Tor. "
                         "Nobody else can see it.</p>"
                         f'<div class="file"><b>{esc(drop.get("name", "file"))}</b><span>{esc(_fmt_bytes(int(drop.get("size", 0))))}'
                         "</span>" + ('<span class="muted">already downloaded — the link allows no more</span>' if used_up else
                                      f'<a class="button" href="/drop/{token}/file{keyq}">Download</a>') + "</div>")
        else:
            parts.append(f"<h1>{who} asks you for a file</h1><p>It goes straight to {who}'s computer through Tor. "
                         "Nobody else can see it.</p>")
        if drop.get("back"):
            parts.append(f'<h2>Send something {"back " if drop.get("path") else ""}to {who}</h2>'
                         f'<form method="post" action="/drop/{token}/back" enctype="multipart/form-data">'
                         f'<input type="hidden" name="k" value="{esc(key)}"><input type="file" name="file" required '
                         'aria-label="File"> <button>Send</button><span class="muted"> · up to 2 GB</span></form>')
    parts.append('<div class="ad"><b>Get ZeroNode — free</b><br>Private chats, groups and file sharing through Tor. '
                 "No account, no server, no phone number.<br>github.com/MysteryTofficial/ZeroNode</div>"
                 '<p class="muted small">This page has no scripts and loads nothing from other sites.</p>')
    return ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" "
            "content=\"width=device-width,initial-scale=1\"><title>ZeroNode drop</title><style>"
            "body{margin:0;background:#0E1116;color:#E7ECF3;font:16px/1.5 system-ui,sans-serif}"
            "main{max-width:560px;margin:40px auto;padding:0 20px}.top{display:flex;justify-content:space-between;"
            "color:#9AA6B8;font-size:14px}h1{font-size:24px;margin:24px 0 6px}h2{font-size:17px;margin:28px 0 8px}"
            ".file{display:flex;flex-wrap:wrap;gap:10px;align-items:center;background:#151A21;border:1px solid #263040;"
            "border-radius:14px;padding:14px 16px;margin:18px 0}.file b{flex:1 1 100%}.muted{color:#9AA6B8}"
            ".small{font-size:13px}.button,button{background:#3B82F6;color:#fff;border:0;border-radius:10px;padding:10px 18px;"
            "font:inherit;font-weight:600;text-decoration:none;cursor:pointer}.note{background:#2A2113;border:1px solid "
            "#5C4520;border-radius:10px;padding:10px 14px}input{font:inherit;color:#E7ECF3;background:#0B0E13;border:1px solid "
            "#263040;border-radius:10px;padding:8px}.ad{margin-top:36px;padding:14px 16px;border-radius:14px;"
            "background:#151A21;color:#C9D2DF;font-size:14px}</style></head><body><main>"
            + "".join(parts) + "</main></body></html>")


class DropServer:
    """The drop pages and files on 127.0.0.1 (each drop link's onion service points here)."""

    def __init__(self, get_drop: Callable[[str], Optional[dict[str, Any]]], on_download: Callable[[str], bool],
                 on_return: Callable[[str, Path, str], None], back_dir: Callable[[], Path]) -> None:
        self.get_drop, self.on_download, self.on_return, self.back_dir = get_drop, on_download, on_return, back_dir
        self.server: Optional[asyncio.AbstractServer] = None
        self.port = 0
        self.keys: dict[str, tuple[str, float]] = {}       # unlock key -> (token, valid until)
        self.tries: dict[str, list[float]] = {}            # token -> wrong password times

    async def start(self) -> int:
        self.server = await asyncio.start_server(self._handle, "127.0.0.1", 0)
        self.port = self.server.sockets[0].getsockname()[1]
        return self.port

    async def stop(self) -> None:
        if self.server is not None:
            self.server.close()
            with contextlib.suppress(Exception):
                await self.server.wait_closed()
            self.server = None

    # -- HTTP ------------------------------------------------------------------------------------------------------
    def _head(self, status: int, ctype: str, length: int, extra: Any = ()) -> bytes:
        reason = {200: "OK", 303: "See Other", 400: "Bad Request", 403: "Forbidden", 404: "Not Found", 410: "Gone",
                  413: "Too Large", 429: "Too Many Requests"}.get(status, "OK")
        rows = [f"HTTP/1.1 {status} {reason}", f"Content-Type: {ctype}", f"Content-Length: {length}", "Connection: close",
                f"Content-Security-Policy: {_CSP}", "X-Content-Type-Options: nosniff", "Referrer-Policy: no-referrer",
                "X-Frame-Options: DENY", "Cache-Control: no-store"] + [f"{k}: {v}" for k, v in extra]
        return ("\r\n".join(rows) + "\r\n\r\n").encode("latin-1", "replace")

    async def _page(self, writer: asyncio.StreamWriter, status: int, body: str) -> None:
        data = body.encode("utf-8")
        writer.write(self._head(status, "text/html; charset=utf-8", len(data)) + data)
        await writer.drain()

    async def _gone(self, writer: asyncio.StreamWriter) -> None:
        await self._page(writer, 410, "<!doctype html><meta charset=\"utf-8\"><title>ZeroNode drop</title><body style=\""
                         "background:#0E1116;color:#E7ECF3;font:16px system-ui;padding:40px\"><h1>This link doesn't work "
                         "anymore</h1><p>It expired, was used up or was stopped by the person who made it.</p>")

    def _key_ok(self, token: str, key: str) -> bool:
        entry = self.keys.get(key)
        return bool(entry and entry[0] == token and entry[1] > time.time())

    async def _handle(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            head = await asyncio.wait_for(reader.readuntil(b"\r\n\r\n"), timeout=30)
            if len(head) > 16384:
                return
            request, *lines = head.decode("latin-1").split("\r\n")
            method, target, _version = (request.split(" ") + ["", "", ""])[:3]
            headers = {k.strip().lower(): v.strip() for k, _, v in (line.partition(":") for line in lines if ":" in line)}
            path, _, query = target.partition("?")
            m = re.fullmatch(r"/drop/([A-Za-z0-9_-]+)(/file|/unlock|/back)?/?", path)
            if not m or not _TOKEN_RE.fullmatch(m.group(1)):
                return await self._page(writer, 404, "<!doctype html><title>Not found</title><p>Not found.</p>")
            token, action = m.group(1), m.group(2) or ""
            drop = self.get_drop(token)
            if drop is None or not drop_is_open(drop):
                return await self._gone(writer)
            key = (parse_qs(query).get("k") or [""])[0]
            unlocked = not drop.get("pw") or self._key_ok(token, key)
            if method == "GET" and action == "":
                return await self._page(writer, 200, drop_page(drop, key if unlocked else "", ask_password=not unlocked))
            if method == "POST" and action == "/unlock":
                return await self._unlock(reader, writer, headers, drop)
            if method == "GET" and action == "/file":
                if not unlocked:
                    return await self._page(writer, 403, drop_page(drop, ask_password=True))
                return await self._file(writer, drop)
            if method == "POST" and action == "/back" and drop.get("back"):
                return await self._back(reader, writer, headers, drop)
            return await self._page(writer, 400, "<!doctype html><title>?</title><p>That doesn't work here.</p>")
        except (asyncio.IncompleteReadError, asyncio.LimitOverrunError, asyncio.TimeoutError, ConnectionError):
            return
        finally:
            with contextlib.suppress(Exception):
                writer.close()

    async def _unlock(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter, headers: dict[str, str],
                      drop: dict[str, Any]) -> None:
        token = drop["token"]
        now = time.time()
        tries = [t for t in self.tries.get(token, []) if now - t < 600]
        if len(tries) >= DROP_PASSWORD_TRIES:
            return await self._page(writer, 429, drop_page(drop, message="Too many wrong passwords — try again in a few "
                                                                          "minutes.", ask_password=True))
        length = int(headers.get("content-length", "0") or 0)
        if not 0 < length <= 4096:
            return await self._page(writer, 400, drop_page(drop, ask_password=True))
        body = (await reader.readexactly(length)).decode("utf-8", "replace")
        password = (parse_qs(body).get("password") or [""])[0]
        ok = await asyncio.get_running_loop().run_in_executor(None, check_drop_password, password, str(drop.get("pw", "")))
        if not ok:
            self.tries[token] = tries + [now]
            await asyncio.sleep(1.0)
            return await self._page(writer, 403, drop_page(drop, message="That's not the password.", ask_password=True))
        self.tries.pop(token, None)
        key = secrets.token_urlsafe(18)
        self.keys = {k: v for k, v in self.keys.items() if v[1] > now}
        self.keys[key] = (token, now + 3600)
        return await self._page(writer, 200, drop_page(drop, key))

    async def _file(self, writer: asyncio.StreamWriter, drop: dict[str, Any]) -> None:
        path = Path(str(drop.get("path", "")))
        if not drop.get("path") or not path.is_file():
            return await self._gone(writer)
        if not self.on_download(drop["token"]):  # counted when it starts: "1 download" really means one
            return await self._page(writer, 410, drop_page(drop))
        name = str(drop.get("name") or path.name).replace('"', "").replace("\r", "").replace("\n", "")
        size = path.stat().st_size
        writer.write(self._head(200, "application/octet-stream", size,
                                [("Content-Disposition", f"attachment; filename*=UTF-8''{quote(name)}")]))
        with path.open("rb") as handle:
            while True:
                chunk = handle.read(256 * 1024)
                if not chunk:
                    break
                writer.write(chunk)
                await writer.drain()

    async def _back(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter, headers: dict[str, str],
                    drop: dict[str, Any]) -> None:
        """A file sent back (a form upload, streamed to disk — never held in memory)."""
        length = int(headers.get("content-length", "0") or 0)
        boundary_m = re.search(r'boundary="?([^";]+)"?', headers.get("content-type", ""))
        if not boundary_m or not 0 < length <= DROP_BACK_MAX + 65536:
            return await self._page(writer, 413 if length else 400,
                                    drop_page(drop, message="That file is too big (up to 2 GB)."))
        folder = self.back_dir()
        folder.mkdir(parents=True, exist_ok=True)
        temp = folder / f".incoming-{secrets.token_hex(6)}"
        try:
            fields, filename = await read_multipart(reader, length, boundary_m.group(1).encode("latin-1"), temp)
            if drop.get("pw") and not self._key_ok(drop["token"], fields.get("k", "")):
                return await self._page(writer, 403, drop_page(drop, ask_password=True))
            if not filename or not temp.is_file():
                return await self._page(writer, 400, drop_page(drop, fields.get("k", ""), message="Choose a file first."))
            safe = re.sub(r"[^\w.() -]+", "_", Path(filename).name).strip(" .") or "file"
            target = folder / safe
            n = 1
            while target.exists():
                target = folder / f"{Path(safe).stem} ({n}){Path(safe).suffix}"
                n += 1
            os.replace(temp, target)
            with contextlib.suppress(OSError):
                os.chmod(target, 0o600)
            self.on_return(drop["token"], target, safe)
            return await self._page(writer, 200, drop_page(drop, fields.get("k", ""),
                                                           message=f"✔ Sent: {safe} — thank you."))
        finally:
            with contextlib.suppress(OSError):
                temp.unlink()


async def read_multipart(reader: asyncio.StreamReader, length: int, boundary: bytes, target: Path) -> tuple[dict[str, str], str]:
    """Stream a multipart/form-data body: small fields into a dict, the (one) file into *target*."""
    delimiter = b"\r\n--" + boundary
    remaining = length
    buffer = b""

    async def more() -> bool:
        nonlocal remaining, buffer
        if remaining <= 0:
            return False
        chunk = await asyncio.wait_for(reader.read(min(remaining, 256 * 1024)), timeout=120)
        if not chunk:
            raise ConnectionError("upload cut off")
        remaining -= len(chunk)
        buffer += chunk
        return True

    while len(buffer) < len(boundary) + 4 and await more():
        pass
    if not buffer.startswith(b"--" + boundary):
        return {}, ""
    buffer = b"\r\n" + buffer  # so every part starts after a delimiter
    fields: dict[str, str] = {}
    filename = ""
    while True:
        while delimiter not in buffer[:len(delimiter) + 4] and await more():
            pass
        if not buffer.startswith(delimiter):
            break
        buffer = buffer[len(delimiter):]
        while len(buffer) < 2 and await more():
            pass
        if buffer.startswith(b"--"):
            break  # the end
        while b"\r\n\r\n" not in buffer and len(buffer) < 16384 and await more():
            pass
        head, sep, buffer = buffer.partition(b"\r\n\r\n")
        if not sep:
            break
        disposition = head.decode("utf-8", "replace")
        name_m = re.search(r'name="([^"]*)"', disposition)
        file_m = re.search(r'filename="([^"]*)"', disposition)
        is_file = file_m is not None
        sink = target.open("wb") if is_file else None
        value = b""
        try:
            while True:
                at = buffer.find(delimiter)
                if at >= 0:
                    data, buffer = buffer[:at], buffer[at:]
                else:
                    keep = len(delimiter)
                    data, buffer = buffer[:-keep] if len(buffer) > keep else b"", buffer[-keep:] if len(buffer) > keep else buffer
                if sink is not None:
                    sink.write(data)
                elif len(value) < 4096:
                    value += data[:4096 - len(value)]
                if at >= 0:
                    break
                if not await more():
                    break
        finally:
            if sink is not None:
                sink.close()
        if is_file and file_m.group(1):
            filename = file_m.group(1)
        elif name_m and not is_file:
            fields[name_m.group(1)] = value.decode("utf-8", "replace")
    return fields, filename
