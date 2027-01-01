# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 The ZeroNode authors
"""The new interface in real browsers (Chromium ≈ Windows' WebView2, WebKit ≈ Linux's WebKitGTK): sign in, click
through every page, the detail switch, the traffic meter and a picker — no script error, nothing reported as broken.
Needs Playwright (`pip install playwright && python -m playwright install --with-deps chromium webkit`); skipped
without it."""

import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path

import pytest

playwright = pytest.importorskip("playwright.sync_api")

ROOT = Path(__file__).resolve().parent.parent
PASSWORD = "browser test password"


def _free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


@pytest.fixture(scope="module")
def server(tmp_path_factory):
    home = tmp_path_factory.mktemp("zn-webui")
    port = _free_port()
    env = {**os.environ, "ZERONODE_HOME": str(home), "ZERONODE_NO_AUTO_SETUP": "1", "PYTHONUNBUFFERED": "1"}
    setup = (
        "import sys; sys.path.insert(0, sys.argv[1]); import zeronode as zn\n"
        "s = zn.AppSettings(zn.ZERONODE_HOME)\n"
        f"s.set('web_password', zn.hash_web_password({PASSWORD!r})); s.set('web_bind', 'local'); s.set('web_port', {port})\n"
        "s.set('legal_accepted', zn.LEGAL_VERSION)\n"
        "f = zn.FriendsManager(zn.ZERONODE_HOME); f.request('ab' * 32); f.accepted('ab' * 32, 'Mia')\n"
        "f.add_outgoing('ab' * 32, 'hello 😮 from the browser test')\n"
        "g = zn.GroupManager(zn.ZERONODE_HOME); g.create_group('Hiking club', owner='cd' * 32)\n"
    )
    subprocess.run([sys.executable, "-c", setup, str(ROOT)], env=env, check=True, timeout=120)
    log = (home / "server.log").open("w", encoding="utf-8")
    proc = subprocess.Popen([sys.executable, str(ROOT / "zeronode.py"), "--server", "--no-update-check", "--no-tor",
                             "--no-auto-tor", "--tor-source", "system"], env=env, stdout=log, stderr=subprocess.STDOUT)
    deadline = time.time() + 90
    while time.time() < deadline:
        with socket.socket() as probe:
            if probe.connect_ex(("127.0.0.1", port)) == 0:
                break
        time.sleep(0.5)
    else:
        proc.kill()
        pytest.fail("the web interface didn't start:\n" + (home / "server.log").read_text(encoding="utf-8")[-3000:])
    yield {"url": f"http://127.0.0.1:{port}", "log": home / "server.log"}
    proc.terminate()
    proc.wait(timeout=20)


@pytest.mark.parametrize("engine", ["chromium", "webkit"])
def test_every_page_and_control(server, engine):
    errors: list[str] = []
    with playwright.sync_playwright() as p:
        try:
            browser = getattr(p, engine).launch()
        except Exception as exc:  # noqa: BLE001 - this engine isn't installed here
            pytest.skip(f"{engine} not available: {exc}")
        page = browser.new_page()
        page.on("pageerror", lambda exc: errors.append(f"pageerror: {exc}"))
        page.on("console", lambda msg: errors.append(f"console: {msg.text}") if msg.type == "error" else None)
        page.goto(server["url"] + "/")
        page.fill("#pw", PASSWORD)
        page.click("button[type=submit]")
        page.wait_for_selector("#side a[data-iid='home']", timeout=30000)

        # every page in the sidebar tree (branches are open by default; sub-items included)
        ids = page.eval_on_selector_all("#side a[data-iid]",
                                        "els => els.filter(e => e.offsetParent !== null).map(e => e.dataset.iid)")
        assert "settings" in ids and "chats" in ids and "groups_root" in ids, ids
        # Chats and Settings have their own column, so the tree doesn't repeat what's in them
        assert not any(i.startswith("friend:") or i.startswith("settings_") for i in ids), ids
        for iid in ids:
            if not page.is_visible(f"#side a[data-iid='{iid}']"):
                page.click("#side a[data-iid='home']")   # Chats/Settings fold the tree into a rail; Home shows it again
            page.click(f"#side a[data-iid='{iid}']")
            page.wait_for_function("document.getElementById('pagetitle').textContent.length > 0", timeout=15000)
            page.wait_for_timeout(250)
        # the settings page lists its sections, and a click inside a page works (the frame's clicks reach ZeroNode)
        page.click("#side a[data-iid='home']")
        page.click("#side a[data-iid='settings']")
        frame = page.frame_locator("#view")
        frame.locator("a", has_text="Privacy").first.click()
        page.wait_for_function("location.hash.includes('settings_privacy')", timeout=15000)
        # Settings has its own column with every section
        page.click("#list a.setlink[data-iid='settings_notifications']")
        page.wait_for_function("location.hash.includes('settings_notifications')", timeout=15000)
        # Layout & look: a ready-made look changes the window and the pages at once; reset brings the default back
        page.click("#list a.setlink[data-iid='settings_appearance']")
        page.frame_locator("#view").locator("a.preset", has_text="Midnight").click()
        page.wait_for_function("document.documentElement.dataset.accent === 'violet'", timeout=15000)
        page.frame_locator("#view").locator("html[data-messages='bubbles']").wait_for(state="attached", timeout=15000)
        page.frame_locator("#view").locator("a", has_text="Reset to the default layout").click()
        page.wait_for_function("document.documentElement.dataset.accent === 'blue'", timeout=15000)
        # Simple / Advanced
        page.click("#detail button[data-detail='advanced']")
        page.wait_for_timeout(800)
        assert page.get_attribute("#detail button[data-detail='advanced']", "aria-pressed") == "true"
        page.click("#detail button[data-detail='simple']")
        # traffic meter panel
        page.click("#meter")
        assert page.is_visible("#traffic")
        page.click("#traffic-close")
        # a chat: message bar and the emoji picker
        page.click("#side a[data-iid='chats']")
        page.wait_for_selector("#list a.conv[data-iid^='friend:']", timeout=15000)
        friend = page.get_attribute("#list a.conv[data-iid^='friend:']", "data-iid")
        assert page.locator("#list a.conv", has_text="Hiking club").count() == 0   # groups have their own place
        page.click(f"#list a.conv[data-iid='{friend}']")
        page.wait_for_selector("#composer:not([hidden])", timeout=15000)
        # ⓘ Details: the side panel opens with the chat's details and closes again
        page.click("#details-btn")
        page.wait_for_selector("#details:not([hidden])", timeout=10000)
        page.frame_locator("#dview").locator("text=All media").first.wait_for(timeout=15000)
        # 📌 pin the chat: it shows up under Pinned in the sidebar
        page.frame_locator("#dview").locator("text=Pin to the sidebar").first.click()
        page.wait_for_selector(f"#side li.section a[data-iid='{friend}']", state="attached", timeout=20000)
        page.click("#details-close")
        assert page.is_hidden("#details")
        # a group: its own entry on the left, its channels in the column next to it
        page.click("#side a[data-iid='home']")
        group = next(i for i in ids if i.startswith("group:"))
        page.click(f"#side a[data-iid='{group}']")
        page.wait_for_selector("#list a.chan", timeout=15000)
        page.click(f"#list a.chan[data-iid='{group}:chat']")
        page.wait_for_selector("#composer:not([hidden])", timeout=15000)
        assert "on" in (page.get_attribute(f"#side a[data-iid='{group}']", "class") or "")
        # click away and back: the group opens the channel you were in last (not its About page)
        page.click("#side a[data-iid='home']")
        page.wait_for_function("!location.hash.includes('group')", timeout=15000)
        page.click(f"#side a[data-iid='{group}']")
        page.wait_for_function(f"decodeURIComponent(location.hash) === '#{group}:chat'", timeout=15000)
        page.wait_for_selector("#composer:not([hidden])", timeout=15000)
        # a new message updates the channel in place: the same page stays (no reload — on Linux a reloaded frame
        # sometimes stayed blank until you scrolled), the message is there, and the chat is at the newest message
        page.evaluate("document.getElementById('view').contentDocument.__znSame = 1")
        page.fill("#msg", "in-place refresh check")
        page.press("#msg", "Enter")
        page.frame_locator("#view").locator("text=in-place refresh check").first.wait_for(timeout=15000)
        assert page.evaluate("document.getElementById('view').contentDocument.__znSame === 1")
        assert page.evaluate("""(() => { const se = document.getElementById('view').contentDocument.scrollingElement;
                                         return se.scrollHeight - se.scrollTop - se.clientHeight < 80; })()""")
        page.click("#emoji")
        page.wait_for_selector("#modal:not([hidden]) .choice-grid button", timeout=10000)
        page.click("#modal .choice-grid button >> nth=0")
        assert page.input_value("#msg") != ""
        # 🏷 sticker panel (empty here) → Manage… opens Settings → Stickers
        page.click("#stickers")
        page.wait_for_selector("#stickerpanel:not([hidden])", timeout=10000)
        page.wait_for_selector("#stkgrid >> text=No stickers yet", timeout=10000)
        page.click("#stkmanage")
        page.wait_for_function("location.hash.includes('settings_stickers')", timeout=15000)
        page.frame_locator("#view").locator("text=Add stickers").first.wait_for(timeout=15000)
        page.click(f"#side a[data-iid='{group}']")
        page.wait_for_selector("#list a.chan", timeout=15000)
        page.click(f"#list a.chan[data-iid='{group}:chat']")
        page.wait_for_selector("#composer:not([hidden])", timeout=15000)
        # 🎞 GIF panel: the GIFs from your chats; KLIPY only as an optional pointer (no key here)
        page.click("#gif")
        page.wait_for_selector("#gifs:not([hidden])", timeout=10000)
        page.wait_for_selector("#gifgrid >> text=GIFs you send or receive", timeout=15000)
        assert "optional" in page.inner_text("#gifgrid") and "Powered by" not in page.inner_text("#gifs")
        page.keyboard.press("Escape")
        page.wait_for_selector("#gifs[hidden]", state="attached", timeout=5000)
        # Manage… opens Settings → GIFs (favourites, names, hiding, your own GIFs, KLIPY)
        page.click("#gif")
        page.wait_for_selector("#gifs:not([hidden])", timeout=10000)
        page.click("#gifmanage")
        page.wait_for_function("location.hash.includes('settings_gifs')", timeout=15000)
        page.frame_locator("#view").locator("text=Add GIFs").first.wait_for(timeout=15000)
        page.frame_locator("#view").locator("text=KLIPY search").first.wait_for(timeout=15000)
        browser.close()
    reported = [line for line in server["log"].read_text(encoding="utf-8").splitlines() if "Interface error" in line]
    assert not errors and not reported, json.dumps(errors + reported, ensure_ascii=False)[:3000]


@pytest.mark.parametrize("engine", ["chromium", "webkit"])
def test_phone(server, engine):
    """A phone-sized screen: the bottom tabs, the chat list full screen, a chat with ← back; installable (manifest,
    icon, a service worker that caches nothing)."""
    errors: list[str] = []
    with playwright.sync_playwright() as p:
        try:
            browser = getattr(p, engine).launch()
        except Exception as exc:  # noqa: BLE001 - this engine isn't installed here
            pytest.skip(f"{engine} not available: {exc}")
        page = browser.new_page(viewport={"width": 390, "height": 844}, has_touch=True)
        page.on("pageerror", lambda exc: errors.append(f"pageerror: {exc}"))
        page.goto(server["url"] + "/")
        page.fill("#pw", PASSWORD)
        page.click("button[type=submit]")
        page.wait_for_selector("#tabs a[data-iid='chats']", timeout=30000)
        assert page.is_hidden("#side")                       # the sidebar waits behind "More"
        page.click("#tabs a[data-iid='chats']")
        page.wait_for_selector("#list a.conv", timeout=15000)
        assert page.is_visible("#list") and page.is_hidden("#center")
        page.click("#list a.conv >> nth=0")
        page.wait_for_selector("#composer:not([hidden])", timeout=15000)
        assert page.is_visible("#center") and page.is_visible("#up")
        page.click("#up")
        page.wait_for_selector("#list a.conv", timeout=15000)
        assert page.is_hidden("#center")
        page.click("#tabs a[data-iid='more']")
        assert page.is_visible("#side") and "web interface of" in page.inner_text("#side")
        manifest = page.request.get(server["url"] + "/manifest.webmanifest")
        assert manifest.ok and manifest.json()["display"] == "standalone"
        assert page.request.get(server["url"] + "/icon-192.png").ok and page.request.get(server["url"] + "/sw.js").ok
        browser.close()
    assert not errors, json.dumps(errors)[:2000]


def test_voice_message(server):
    """🎤 in a chat: Chromium's fake microphone records, ⏹ sends — it arrives as a voice-….wav message that plays
    right in the chat (16 kHz mono WAV, the same as the classic window records)."""
    errors: list[str] = []
    with playwright.sync_playwright() as p:
        try:
            browser = p.chromium.launch(args=["--use-fake-ui-for-media-stream", "--use-fake-device-for-media-stream"])
        except Exception as exc:  # noqa: BLE001 - not installed here
            pytest.skip(f"chromium not available: {exc}")
        page = browser.new_page()
        page.on("pageerror", lambda exc: errors.append(f"pageerror: {exc}"))
        page.goto(server["url"] + "/")
        page.fill("#pw", PASSWORD)
        page.click("button[type=submit]")
        page.wait_for_selector("#side a[data-iid='chats']", timeout=30000)
        page.click("#side a[data-iid='chats']")
        page.wait_for_selector("#list a.conv[data-iid^='friend:']", timeout=15000)
        page.click("#list a.conv[data-iid^='friend:']")
        page.wait_for_selector("#composer:not([hidden])", timeout=15000)
        page.click("#voice")
        page.wait_for_selector("#voice.rec", timeout=10000)
        assert page.is_visible("#voice-cancel")
        page.wait_for_timeout(2000)
        page.click("#voice")                                 # ⏹ stop and send
        page.wait_for_selector("#voice:not(.rec)", timeout=10000)
        page.frame_locator("#view").locator("audio.voice").first.wait_for(state="attached", timeout=30000)
        assert "voice-" in page.frame_locator("#view").locator(".msg-voice").last.inner_text()
        # ✕ throws a recording away
        page.click("#voice")
        page.wait_for_selector("#voice.rec", timeout=10000)
        page.click("#voice-cancel")
        page.wait_for_selector("#voice:not(.rec)", timeout=10000)
        assert page.frame_locator("#view").locator(".msg-voice").count() == 1
        browser.close()
    assert not errors, json.dumps(errors)[:2000]


def _png(width: int, height: int) -> bytes:
    """A plain red PNG (no Pillow needed)."""
    import struct
    import zlib
    raw = b"".join(b"\x00" + bytes((200, 40, 40)) * width for _ in range(height))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


@pytest.mark.parametrize("engine", ["chromium", "webkit"])
def test_picture_viewer(server, engine, tmp_path):
    """🖼 A picture in a chat opens big on a click: zoom with the wheel, 0 fits it again, Esc closes."""
    errors: list[str] = []
    picture = tmp_path / f"holiday-{engine}.png"
    picture.write_bytes(_png(1200, 900))
    with playwright.sync_playwright() as p:
        try:
            browser = getattr(p, engine).launch()
        except Exception as exc:  # noqa: BLE001 - this engine isn't installed here
            pytest.skip(f"{engine} not available: {exc}")
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.on("pageerror", lambda exc: errors.append(f"pageerror: {exc}"))
        page.goto(server["url"] + "/")
        page.fill("#pw", PASSWORD)
        page.click("button[type=submit]")
        page.wait_for_selector("#side a[data-iid='chats']", timeout=30000)
        page.click("#side a[data-iid='chats']")
        page.wait_for_selector("#list a.conv[data-iid^='friend:']", timeout=15000)
        page.click("#list a.conv[data-iid^='friend:']")
        page.wait_for_selector("#composer:not([hidden])", timeout=15000)
        with page.expect_file_chooser() as chooser:
            page.click("#attach")
        chooser.value.set_files(str(picture))
        pic = page.frame_locator("#view").locator("img.meme").last
        pic.wait_for(timeout=30000)
        pic.click()
        page.wait_for_selector("#lightbox:not([hidden])", timeout=10000)
        page.wait_for_function("document.getElementById('lb-img').naturalWidth > 0", timeout=15000)
        fitted = page.inner_text("#lb-zoom")
        box = page.locator("#lb-stage").bounding_box()
        page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        page.mouse.wheel(0, -600)
        page.wait_for_function(f"document.getElementById('lb-zoom').textContent !== {fitted!r}", timeout=5000)
        assert page.evaluate("document.getElementById('lb-stage').classList.contains('zoomed')")
        page.keyboard.press("0")
        page.wait_for_function("!document.getElementById('lb-stage').classList.contains('zoomed')", timeout=5000)
        page.keyboard.press("Escape")
        page.wait_for_selector("#lightbox[hidden]", state="attached", timeout=5000)
        big = page.request.get(server["url"] + "/res/full/" + page.frame_locator("#view").locator("img.meme").last
                               .get_attribute("src").rsplit("/", 1)[1])
        assert big.ok and big.headers["content-type"].startswith("image/")
        assert page.request.get(server["url"] + "/res/full/" + "0" * 64).status == 404   # only pictures shown in a chat
        browser.close()
    assert not errors, json.dumps(errors)[:2000]
