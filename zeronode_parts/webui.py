# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 The ZeroNode authors
"""The web interface: a small HTTP(S) server for using ZeroNode from a browser (a server in your home network, or
your own PC). Stdlib only (plus `cryptography` for the HTTPS certificate). Everything the pages *do* is ZeroNode's
own code — this file only carries clicks and pages between the browser and the app (see ``WebBackend``)."""

from __future__ import annotations

import asyncio
import contextlib
import datetime as _dt
import hashlib
import hmac
import ipaddress
import json
import os
import re
import secrets
import socket
import ssl
import time
from pathlib import Path
from typing import Any, Callable, Optional
from urllib.parse import parse_qs, unquote, urlsplit

WEB_DEFAULT_PORT = 8765
WEB_SESSION_IDLE_S = 12 * 3600
WEB_MAX_BODY = 64 * 1024            # JSON requests
WEB_MAX_UPLOAD = 8 * 1024 ** 3      # one uploaded file (streamed to disk)
WEB_LOGIN_FAILS = 5                 # wrong passwords before a pause (per address)

WEB_DISCLAIMER = (
    "Never forward this port on your router or make it reachable from the internet (no port forwarding, no "
    "DMZ, no reverse proxy to the outside). Anyone who reaches it can try passwords, and whoever gets in can "
    "read and send your messages. To use it away from home, connect to your home network with a VPN "
    "(e.g. WireGuard or Tailscale) or an SSH tunnel.")


# -- passwords ------------------------------------------------------------------------------------------------
def hash_web_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2 ** 15, r=8, p=1, maxmem=64 * 1024 * 1024)
    return f"scrypt${salt.hex()}${digest.hex()}"


def check_web_password(password: str, stored: str) -> bool:
    try:
        kind, salt_hex, digest_hex = str(stored).split("$")
        if kind != "scrypt":
            return False
        digest = hashlib.scrypt(str(password).encode("utf-8"), salt=bytes.fromhex(salt_hex), n=2 ** 15, r=8, p=1,
                                maxmem=64 * 1024 * 1024)
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(digest.hex(), digest_hex)


# -- HTTPS for the home network (a certificate made here; the browser warns once) -----------------------------
def lan_addresses() -> list[str]:
    """This computer's addresses in the local network (best effort, no traffic is sent)."""
    found: list[str] = []
    with contextlib.suppress(OSError):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(("192.0.2.1", 9))  # (TEST-NET address: nothing is sent, it only picks the interface)
            found.append(probe.getsockname()[0])
    with contextlib.suppress(OSError):
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            address = str(info[4][0])
            if address not in found and not address.startswith("127."):
                found.append(address)
    return found


def ensure_tls_certificate(folder: Path) -> tuple[Path, Path, str]:
    """A self-signed certificate for this computer (made once). Returns (cert, key, SHA-256 fingerprint)."""
    folder.mkdir(parents=True, exist_ok=True)
    cert_path, key_path = folder / "web-cert.pem", folder / "web-key.pem"
    if not (cert_path.is_file() and key_path.is_file()):
        from cryptography import x509
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import ec
        from cryptography.x509.oid import NameOID
        key = ec.generate_private_key(ec.SECP256R1())
        name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "ZeroNode web interface")])
        alt: list[Any] = [x509.DNSName("localhost"), x509.DNSName(socket.gethostname() or "zeronode")]
        for address in ["127.0.0.1", *lan_addresses()]:
            with contextlib.suppress(ValueError):
                alt.append(x509.IPAddress(ipaddress.ip_address(address)))
        now = _dt.datetime.now(_dt.timezone.utc)
        cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
                .serial_number(x509.random_serial_number()).not_valid_before(now - _dt.timedelta(days=1))
                .not_valid_after(now + _dt.timedelta(days=3650))
                .add_extension(x509.SubjectAlternativeName(alt), critical=False)
                .sign(key, hashes.SHA256()))
        fd = os.open(key_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "wb") as handle:
            handle.write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                           serialization.NoEncryption()))
        cert_path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    der = ssl.PEM_cert_to_DER_cert(cert_path.read_text(encoding="ascii"))
    fingerprint = ":".join(f"{b:02X}" for b in hashlib.sha256(der).digest())
    return cert_path, key_path, fingerprint


# -- the server ---------------------------------------------------------------------------------------------------
# What the built-in player plays (with the codecs the system's web view already has). Everything else opens in the
# person's own player.
MEDIA_MIME = {".mp4": "video/mp4", ".m4v": "video/mp4", ".webm": "video/webm", ".ogv": "video/ogg",
              ".mp3": "audio/mpeg", ".m4a": "audio/mp4", ".aac": "audio/aac", ".flac": "audio/flac", ".ogg": "audio/ogg",
              ".oga": "audio/ogg", ".opus": "audio/ogg", ".wav": "audio/wav"}


class WebBackend:
    """What the web server needs from the app. Every method may be called from the asyncio thread; the app runs the
    real work on its own UI thread."""

    async def page(self, iid: str) -> dict[str, Any]: ...            # {"iid","title","html","digest","composer"}
    async def view_html(self, iid: str) -> str: ...                   # the page itself (a document for the frame)
    # local=True: the desktop app's own window (signed in with a one-time token): it may hand over file paths from the
    # system's file dialogs and open files on this computer.
    async def click(self, iid: str, url: str, answers: list[Any], local: bool = False) -> dict[str, Any]: ...
    async def address(self, iid: str, text: str, answers: list[Any], local: bool = False) -> dict[str, Any]: ...
    async def send(self, iid: str, text: str, upload: str, path: str = "", local: bool = False,
                   at: float = 0.0) -> dict[str, Any]: ...
    async def state(self) -> dict[str, Any]: ...
    async def quit(self) -> None: ...
    async def conversations(self) -> list[dict[str, Any]]: ...
    async def site(self, url: str, resource: bool, local: bool = False) -> tuple[int, str, bytes, str]: ...
    def resource(self, kind: str, key: str) -> Optional[bytes]: ...  # png for /res/<kind>/<key>
    def file_path(self, content_id: str) -> Optional[Path]: ...
    def upload_dir(self) -> Path: ...
    def password_hash(self) -> str: ...
    def nav_items(self) -> list[dict[str, str]]: ...
    def info(self) -> dict[str, Any]: ...

    def can_pick(self) -> bool:
        return False

    def icon_png(self, size: int) -> Optional[bytes]:
        return None

    def media_path(self, content_id: str) -> Optional[Path]:
        return None

    async def watch(self, cid: str, update: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        return {}

    async def pick(self, kind: str, initial: str) -> Optional[list[str]]:
        return None
    def log(self, tag: str, message: str) -> None: ...


class WebServer:
    """HTTP/1.1, one request per connection read, Keep-Alive not needed. Cookie session + CSRF header for changes."""

    def __init__(self, backend: WebBackend, host: str, port: int, tls: Optional[ssl.SSLContext] = None) -> None:
        self.backend, self.host, self.port, self.tls = backend, host, port, tls
        self.server: Optional[asyncio.AbstractServer] = None
        self.sessions: dict[str, dict[str, Any]] = {}
        self.failures: dict[str, list[float]] = {}                # address -> wrong (or still being checked) passwords
        self._hashing = asyncio.Semaphore(2)                      # scrypt needs 32 MB and a core per check
        self.downloads: dict[str, tuple[Path, str, float]] = {}   # token -> (file, name, expires)
        self.uploads: dict[str, tuple[Path, float]] = {}          # token -> (file, when)
        self.auto_tokens: dict[str, float] = {}                   # one-time sign-in for the desktop window

    def issue_auto_token(self) -> str:
        """A one-time, 2-minute sign-in token for the app's own window (only on a this-computer-only server)."""
        token = secrets.token_urlsafe(32)
        now = time.time()
        self.auto_tokens = {t: e for t, e in self.auto_tokens.items() if e > now}
        self.auto_tokens[token] = now + 120
        return token

    async def start(self) -> None:
        self.server = await asyncio.start_server(self._client, self.host, self.port, ssl=self.tls,
                                                 limit=WEB_MAX_BODY * 2)

    async def stop(self) -> None:
        if self.server is not None:
            self.server.close()
            with contextlib.suppress(Exception):
                await asyncio.wait_for(self.server.wait_closed(), 3)
            self.server = None

    def offer_download(self, path: Path, name: str) -> str:
        token = secrets.token_urlsafe(18)
        self.downloads[token] = (path, name, time.time() + 600)
        return token

    def upload_path(self, token: str) -> Optional[Path]:
        entry = self.uploads.get(str(token))
        return entry[0] if entry else None

    # -- plumbing -------------------------------------------------------------------------------------------------
    async def _client(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        try:
            await asyncio.wait_for(self._handle(reader, writer), timeout=3600)
        except (asyncio.TimeoutError, ConnectionError, asyncio.IncompleteReadError, ssl.SSLError, ValueError):
            pass
        except Exception as exc:  # noqa: BLE001 - one broken request never stops the server
            with contextlib.suppress(Exception):
                self.backend.log("err", f"Web interface: {type(exc).__name__}: {exc}")
        finally:
            with contextlib.suppress(Exception):
                writer.close()

    async def _handle(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        head = await asyncio.wait_for(reader.readuntil(b"\r\n\r\n"), timeout=30)
        if len(head) > 16384:
            return
        lines = head.decode("latin-1").split("\r\n")
        method, target, _version = (lines[0].split(" ") + ["", "", ""])[:3]
        headers = {}
        for line in lines[1:]:
            if ":" in line:
                key, value = line.split(":", 1)
                headers[key.strip().lower()] = value.strip()
        peer = (writer.get_extra_info("peername") or ("?", 0))[0]
        url = urlsplit(target)
        path, query = unquote(url.path), parse_qs(url.query)
        length = int(headers.get("content-length", "0") or 0)

        if not self._host_ok(headers.get("host", "")):
            return await self._send(writer, 421, b"Misdirected request", "text/plain")
        session = self._session(headers)

        # Public: the login page and its files.
        if method == "GET" and path in ("/app.css", "/app.js", "/login.js", "/page.css"):
            from . import webui_assets as assets
            body = {"/app.css": assets.APP_CSS, "/app.js": assets.APP_JS, "/login.js": assets.LOGIN_JS,
                    "/page.css": assets.PAGE_CSS}[path]
            return await self._send(writer, 200, body.encode("utf-8"),
                                    "text/css" if path.endswith(".css") else "text/javascript")
        if method == "GET" and path in ("/manifest.webmanifest", "/sw.js"):  # installing it on a phone (nothing secret)
            from . import webui_assets as assets
            if path == "/sw.js":
                return await self._send(writer, 200, assets.SERVICE_WORKER_JS.encode("utf-8"), "text/javascript")
            return await self._send(writer, 200, assets.MANIFEST_JSON.encode("utf-8"), "application/manifest+json")
        if method == "GET" and path in ("/icon-192.png", "/icon-512.png", "/apple-touch-icon.png"):
            png = self.backend.icon_png({"/icon-192.png": 192, "/icon-512.png": 512}.get(path, 180))
            if png is None:
                return await self._send(writer, 404, b"", "text/plain")
            return await self._send(writer, 200, png, "image/png", cache=True)
        if method == "POST" and path == "/api/login":
            return await self._login(reader, writer, headers, peer, length)
        if method == "GET" and path == "/" and _q(query, "auto"):
            expires = self.auto_tokens.pop(_q(query, "auto"), 0.0)
            if expires < time.time() or self.host not in ("127.0.0.1", "::1", "localhost"):
                return await self._send(writer, 403, b"This sign-in link was already used or has expired.", "text/plain")
            token = secrets.token_urlsafe(32)
            self.sessions[token] = {"id": token, "csrf": secrets.token_urlsafe(24), "seen": time.time(), "local": True}
            return await self._send(writer, 302, b"", "text/plain", extra=[
                ("Location", "/"), ("Set-Cookie", f"zn_s={token}; Path=/; HttpOnly; SameSite=Strict")])
        if method == "GET" and path == "/":
            from . import webui_assets as assets
            page = assets.APP_HTML if session else assets.LOGIN_HTML
            info = self.backend.info()
            page = page.replace("{{TITLE}}", _esc(info.get("title", "ZeroNode")))
            return await self._send(writer, 200, page.encode("utf-8"), "text/html; charset=utf-8")
        if session is None:
            return await self._send(writer, 401, b'{"error":"login"}', "application/json")
        if method == "POST" and path == "/api/clienterror" and 0 < length <= 4096:
            with contextlib.suppress(ValueError, UnicodeDecodeError):
                message = str(json.loads((await reader.readexactly(length)).decode("utf-8")).get("message", ""))[:600]
                self.backend.log("err", f"Interface error (please report it): {message}")
            return await self._send(writer, 204, b"", "text/plain")

        # Signed in. Every change needs the CSRF header (a page elsewhere can't make your browser do things here).
        if method == "POST" and not hmac.compare_digest(headers.get("x-zn-csrf", ""), session["csrf"]):
            return await self._send(writer, 403, b'{"error":"csrf"}', "application/json")
        session["seen"] = time.time()
        if method == "POST" and path == "/api/upload":
            return await self._upload(reader, writer, query, length)
        body = b""
        if method == "POST":
            if length > WEB_MAX_BODY:
                return await self._send(writer, 413, b'{"error":"too big"}', "application/json")
            body = await reader.readexactly(length) if length else b""
        try:
            data = json.loads(body.decode("utf-8")) if body else {}
        except ValueError:
            data = {}
        if not isinstance(data, dict):
            data = {}
        result: Any
        local = bool(session.get("local"))
        if method == "GET" and path == "/api/session":
            result = dict(self.backend.info(), csrf=session["csrf"], nav=self.backend.nav_items(), local=local,
                          pick=local and self.backend.can_pick())
        elif method == "POST" and path == "/api/pick" and local:  # the app's own window: the system's file dialog
            paths = await self.backend.pick(str(data.get("kind", "")), str(data.get("initial", "")))
            result = {"unsupported": True} if paths is None else {"paths": paths}
        elif method == "GET" and path == "/api/watch":
            result = await self.backend.watch(_q(query, "cid"))
        elif method == "POST" and path == "/api/watch":
            result = await self.backend.watch(str(data.get("cid", "")), data)
        elif method == "GET" and path == "/api/stickers":   # 🏷 the sticker panel
            result = await self.backend.stickers()
        elif method == "POST" and path == "/api/stickers/send":
            result = await self.backend.sticker_send(str(data.get("iid", "")), str(data.get("id", "")))
        elif method == "GET" and path == "/api/klipy":   # 🎞 GIF search (through Tor, by ZeroNode itself)
            try:
                page = int(_q(query, "page") or 1)
            except ValueError:
                page = 1
            result = await self.backend.klipy_search(_q(query, "q"), page)
        elif method == "POST" and path == "/api/klipy/send":
            result = await self.backend.klipy_send(str(data.get("iid", "")), str(data.get("slug", "")),
                                                   str(data.get("cid", "")))
        elif method == "GET" and path == "/api/conversations":
            result = {"items": await self.backend.conversations()}
        elif method == "GET" and path == "/api/nav":
            result = {"nav": self.backend.nav_items()}
        elif method == "POST" and path == "/api/quit" and local:
            await self.backend.quit()
            result = {"ok": True}
        elif method == "POST" and path == "/api/logout":
            self.sessions.pop(session["id"], None)
            return await self._send(writer, 200, b"{}", "application/json",
                                    extra=[("Set-Cookie", "zn_s=; Max-Age=0; Path=/; HttpOnly; SameSite=Strict")])
        elif method == "GET" and path == "/api/page":
            result = await self.backend.page(_q(query, "iid") or "home")
            if _q(query, "digest") and _q(query, "digest") == result.get("digest"):
                result = {"same": True, "digest": result.get("digest"), "unread": result.get("unread")}
            else:
                result.pop("html", None)  # the page itself loads into the frame from /view
        elif method == "GET" and path == "/site":  # a ZeroNode website (its pages, pictures and stylesheets)
            status, ctype, body, location = await self.backend.site(_q(query, "u"), _q(query, "r") == "1", local)
            if location:
                return await self._send(writer, 302, b"", "text/plain", extra=[("Location", location)])
            return await self._send(writer, status, body, ctype, frame=True, cache=_q(query, "r") == "1")
        elif method == "GET" and path == "/view":
            html = await self.backend.view_html(_q(query, "iid") or "home")
            return await self._send(writer, 200, html.encode("utf-8"), "text/html; charset=utf-8", frame=True)
        elif method == "POST" and path == "/api/click":
            result = await self.backend.click(str(data.get("iid", "home")), str(data.get("url", "")),
                                              list(data.get("answers") or []), local)
        elif method == "POST" and path == "/api/address":
            result = await self.backend.address(str(data.get("iid", "home")), str(data.get("text", "")),
                                                list(data.get("answers") or []), local)
        elif method == "POST" and path == "/api/send":
            try:
                at = float(data.get("at") or 0)
            except (TypeError, ValueError):
                at = 0.0
            result = await self.backend.send(str(data.get("iid", "")), str(data.get("text", "")),
                                             str(data.get("upload", "")), str(data.get("path", "")), local, at)
        elif method == "GET" and path == "/api/state":
            result = dict(await self.backend.state(_q(query, "since")), local=local)
        elif method == "GET" and path.startswith("/res/full/"):   # 🖼 a picture at viewing size (the zoomable viewer)
            data = await self.backend.full_image(path[len("/res/full/"):])
            if data is None:
                return await self._send(writer, 404, b"", "text/plain")
            ctype = "image/webp" if data[:4] == b"RIFF" and data[8:12] == b"WEBP" else \
                "image/gif" if data[:6] in (b"GIF87a", b"GIF89a") else "image/png"
            return await self._send(writer, 200, data, ctype, cache=True)
        elif method == "GET" and path.startswith("/res/"):
            parts = path.split("/")
            png = self.backend.resource(parts[2], parts[3]) if len(parts) == 4 else None
            if png is None:
                return await self._send(writer, 404, b"", "text/plain")
            ctype = "image/webp" if png[:4] == b"RIFF" and png[8:12] == b"WEBP" else \
                "image/gif" if png[:6] in (b"GIF87a", b"GIF89a") else "image/png"   # (a GIF's animated preview)
            return await self._send(writer, 200, png, ctype, cache=True)
        elif method == "GET" and path.startswith("/api/file/"):
            file_path = self.backend.file_path(path[len("/api/file/"):])
            if file_path is None:
                return await self._send(writer, 404, b"not here (download it first)", "text/plain")
            return await self._send_file(writer, file_path, file_path.name)
        elif method == "GET" and path.startswith("/api/media/"):  # the player: a file on this computer, seekable
            media_path = self.backend.media_path(path[len("/api/media/"):])
            if media_path is None:
                return await self._send(writer, 404, b"not playable here", "text/plain")
            return await self._send_media(writer, media_path, headers.get("range", ""))
        elif method == "GET" and path.startswith("/api/dl/"):
            entry = self.downloads.get(path[len("/api/dl/"):])
            if entry is None or entry[2] < time.time() or not entry[0].is_file():
                return await self._send(writer, 404, b"expired", "text/plain")
            return await self._send_file(writer, entry[0], entry[1])
        else:
            return await self._send(writer, 404, b'{"error":"not found"}', "application/json")
        await self._send(writer, 200, json.dumps(result, default=str).encode("utf-8"), "application/json")

    def _host_ok(self, host: str) -> bool:
        """On "this computer only", only local names are accepted (stops a web page tricking your browser into it
        through a DNS name of its own — "DNS rebinding")."""
        if self.host not in ("127.0.0.1", "::1", "localhost"):
            return True
        host = host.strip().lower()
        name = host[1:host.find("]")] if host.startswith("[") else host.split(":", 1)[0]
        return name in ("127.0.0.1", "localhost", "::1")

    def _session(self, headers: dict[str, str]) -> Optional[dict[str, Any]]:
        cookie = headers.get("cookie", "")
        token = ""
        for part in cookie.split(";"):
            key, _, value = part.strip().partition("=")
            if key == "zn_s":
                token = value
        session = self.sessions.get(token) if token else None
        if session is None or time.time() - session["seen"] > WEB_SESSION_IDLE_S:
            if token:
                self.sessions.pop(token, None)
            return None
        return session

    async def _login(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter, headers: dict[str, str],
                     peer: str, length: int) -> None:
        if length > 4096:
            return await self._send(writer, 413, b"{}", "application/json")
        body = await reader.readexactly(length) if length else b""
        now = time.time()
        recent = [t for t in self.failures.get(peer, []) if now - t < 900]
        if len(recent) >= WEB_LOGIN_FAILS and now - recent[-1] < min(30 * 2 ** (len(recent) - WEB_LOGIN_FAILS), 900):
            return await self._send(writer, 429, b'{"error":"Too many wrong passwords - wait a few minutes."}',
                                    "application/json")
        try:
            password = str(json.loads(body.decode("utf-8")).get("password", ""))
        except (ValueError, AttributeError):
            password = ""
        stored = self.backend.password_hash()
        # Counted BEFORE the (slow) check, so many tries sent at once can't all slip past the limit.
        self.failures = {who: times for who, times in self.failures.items() if now - times[-1] < 900}
        self.failures[peer] = recent + [now]
        async with self._hashing:
            ok = bool(stored) and await asyncio.get_running_loop().run_in_executor(
                None, check_web_password, password, stored)
        if not ok:
            self.backend.log("err", f"Web interface: wrong password from {peer}.")
            await asyncio.sleep(1.0)
            return await self._send(writer, 403, b'{"error":"Wrong password."}', "application/json")
        self.failures.pop(peer, None)
        token = secrets.token_urlsafe(32)
        self.sessions = {k: v for k, v in self.sessions.items() if now - v["seen"] < WEB_SESSION_IDLE_S}
        self.sessions[token] = {"id": token, "csrf": secrets.token_urlsafe(24), "seen": now}
        self.backend.log("ok", f"Web interface: signed in from {peer}.")
        secure = "; Secure" if self.tls is not None else ""
        await self._send(writer, 200, b'{"ok":true}', "application/json",
                         extra=[("Set-Cookie", f"zn_s={token}; Path=/; HttpOnly; SameSite=Strict{secure}")])

    async def _upload(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter, query: dict[str, list[str]],
                      length: int) -> None:
        if not 0 < length <= WEB_MAX_UPLOAD:
            return await self._send(writer, 413, b'{"error":"file too big"}', "application/json")
        name = Path(_q(query, "name") or "upload.bin").name.strip(" .")[:150] or "upload.bin"
        folder = self.backend.upload_dir() / secrets.token_hex(8)
        folder.mkdir(parents=True, exist_ok=True)
        target = folder / name
        remaining = length
        with target.open("wb") as handle:
            while remaining:
                chunk = await reader.read(min(remaining, 1024 * 1024))
                if not chunk:
                    raise ConnectionError("upload cut off")
                handle.write(chunk)
                remaining -= len(chunk)
        token = secrets.token_urlsafe(18)
        now = time.time()
        for old, (path, when) in list(self.uploads.items()):  # forget day-old uploads
            if now - when > 86400:
                self.uploads.pop(old, None)
        self.uploads[token] = (target, now)
        await self._send(writer, 200, json.dumps({"token": token, "name": name}).encode("utf-8"), "application/json")

    async def _send_file(self, writer: asyncio.StreamWriter, path: Path, name: str) -> None:
        size = path.stat().st_size
        safe = name.replace('"', "").replace("\r", "").replace("\n", "")
        writer.write(self._head(200, "application/octet-stream", size,
                                [("Content-Disposition", f'attachment; filename="{safe}"')]))
        with path.open("rb") as handle:
            while True:
                chunk = handle.read(1024 * 1024)
                if not chunk:
                    break
                writer.write(chunk)
                await writer.drain()

    async def _send_media(self, writer: asyncio.StreamWriter, path: Path, range_header: str) -> None:
        """Audio and video for the built-in player — with byte ranges, so it can jump anywhere."""
        size = path.stat().st_size
        ctype = MEDIA_MIME.get(path.suffix.lower(), "application/octet-stream")
        start, end, status = 0, size - 1, 200
        match = re.fullmatch(r"bytes=(\d*)-(\d*)", range_header.strip())
        if match and size:
            first, last = match.group(1), match.group(2)
            if first:
                start, end = int(first), min(int(last), size - 1) if last else size - 1
            elif last:  # the last N bytes
                start = max(0, size - int(last))
            if start > end or start >= size:
                return await self._send(writer, 416, b"", "text/plain", extra=[("Content-Range", f"bytes */{size}")])
            status = 206
        extra = [("Accept-Ranges", "bytes")] + ([("Content-Range", f"bytes {start}-{end}/{size}")] if status == 206 else [])
        writer.write(self._head(status, ctype, end - start + 1 if size else 0, extra))
        with path.open("rb") as handle:
            handle.seek(start)
            remaining = end - start + 1 if size else 0
            while remaining > 0:
                chunk = handle.read(min(1024 * 1024, remaining))
                if not chunk:
                    break
                remaining -= len(chunk)
                writer.write(chunk)
                await writer.drain()

    def _head(self, status: int, ctype: str, length: int, extra: Any = (), frame: bool = False,
              cache: bool = False) -> bytes:
        reason = {200: "OK", 204: "No Content", 206: "Partial Content", 416: "Range Not Satisfiable", 302: "Found", 401: "Unauthorized", 403: "Forbidden", 404: "Not Found", 413: "Too Large",
                  421: "Misdirected", 429: "Too Many Requests"}.get(status, "OK")
        csp = ("default-src 'none'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; media-src 'self'; "
               "base-uri 'none'; form-action 'none'; frame-ancestors 'self'" if frame else
               "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
               "connect-src 'self'; frame-src 'self'; manifest-src 'self'; worker-src 'self'; form-action 'self'; "
               "base-uri 'none'; frame-ancestors 'none'")
        rows = [f"HTTP/1.1 {status} {reason}", f"Content-Type: {ctype}", f"Content-Length: {length}",
                "Connection: close", "X-Content-Type-Options: nosniff", "Referrer-Policy: no-referrer",
                f"Content-Security-Policy: {csp}", "X-Frame-Options: SAMEORIGIN",
                # 🎤 only the interface itself may ask for the microphone (voice messages) — pages and websites never
                "Permissions-Policy: camera=(), geolocation=(), payment=(), usb=(), microphone=" + ("()" if frame else "(self)"),
                "Cache-Control: " + ("private, max-age=3600" if cache else "no-store")]
        if self.tls is not None:
            rows.append("Strict-Transport-Security: max-age=31536000")
        rows += [f"{k}: {v}" for k, v in extra]
        return ("\r\n".join(rows) + "\r\n\r\n").encode("latin-1", "replace")

    async def _send(self, writer: asyncio.StreamWriter, status: int, body: bytes, ctype: str, extra: Any = (),
                    frame: bool = False, cache: bool = False) -> None:
        writer.write(self._head(status, ctype, len(body), extra, frame, cache) + body)
        await writer.drain()


def _q(query: dict[str, list[str]], key: str) -> str:
    return (query.get(key) or [""])[0]


def _esc(text: str) -> str:
    return (str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))


def tls_context(cert: Path, key: Path) -> ssl.SSLContext:
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(str(cert), str(key))
    return context


Callback = Callable[..., Any]
