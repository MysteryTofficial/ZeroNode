# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 The ZeroNode authors
"""The interface's own page, styles and script — used by the desktop window and the web interface alike (no external
files, no inline scripts: see the CSP in webui). Icons are simple stroke drawings made for ZeroNode."""

LOGIN_HTML = """<!doctype html>
<html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="referrer" content="no-referrer"><meta name="color-scheme" content="dark light">
<link rel="manifest" href="/manifest.webmanifest"><meta name="theme-color" content="#0E1116">
<link rel="apple-touch-icon" href="/apple-touch-icon.png"><meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="ZeroNode">
<title>Sign in — {{TITLE}}</title><link rel="stylesheet" href="/app.css"></head>
<body class="login"><form id="login" class="card-login" autocomplete="off">
<div class="brand big"><svg viewBox="0 0 24 24" width="30" height="30" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/><path d="M12 3v6M12 15v6M3 12h6M15 12h6"/></svg><span>ZeroNode</span></div>
<p class="muted">{{TITLE}}</p>
<label for="pw">Web interface password</label><input id="pw" type="password" autofocus required>
<button type="submit" class="primary">Sign in</button><p id="err" class="err" role="alert"></p>
<p class="muted small">Never make this page reachable from the internet (no port forwarding).
Away from home, use a VPN or an SSH tunnel.</p></form><script src="/login.js"></script></body></html>
"""

LOGIN_JS = """"use strict";
document.getElementById("login").addEventListener("submit", async (e) => {
  e.preventDefault();
  const err = document.getElementById("err");
  err.textContent = "";
  const r = await fetch("/api/login", {method: "POST", headers: {"Content-Type": "application/json"},
    body: JSON.stringify({password: document.getElementById("pw").value})});
  if (r.ok) { location.reload(); return; }
  try { err.textContent = (await r.json()).error || "Sign-in failed."; } catch (x) { err.textContent = "Sign-in failed."; }
});
"""

APP_HTML = """<!doctype html>
<html lang="en" data-theme="dark"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="referrer" content="no-referrer"><meta name="color-scheme" content="dark light">
<link rel="manifest" href="/manifest.webmanifest"><meta name="theme-color" content="#0E1116">
<link rel="apple-touch-icon" href="/apple-touch-icon.png"><meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="ZeroNode">
<title>{{TITLE}}</title><link rel="stylesheet" href="/app.css"></head>
<body>
<a class="skip" href="#view">Skip to the page</a>
<header id="top">
  <button id="menu" class="icon-btn" aria-label="Show or hide the sidebar" aria-expanded="true" data-icon="menu"></button>
  <div class="brand"><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3"/><path d="M12 3v6M12 15v6M3 12h6M15 12h6"/></svg><span>ZeroNode</span></div>
  <div class="navbtns">
    <button id="back" class="icon-btn" aria-label="Back (Alt+Left)" data-icon="back"></button>
    <button id="fwd" class="icon-btn" aria-label="Forward (Alt+Right)" data-icon="forward"></button>
    <button id="reload" class="icon-btn" aria-label="Reload (F5)" data-icon="reload"></button>
  </div>
  <div class="omni"><span data-icon="search" aria-hidden="true"></span><label for="address" class="sr">Search or go to</label>
    <input id="address" placeholder="Search people, chats, files, sites — or paste a link" autocomplete="off" spellcheck="false">
    <kbd>Ctrl K</kbd></div>
  <button id="meter" class="meter" aria-haspopup="dialog" aria-controls="traffic" aria-label="Network traffic">
    <svg viewBox="0 0 64 22" width="64" height="22" aria-hidden="true"><polyline id="spark-down" class="down" points=""/><polyline id="spark-up" class="up" points=""/></svg>
    <span class="rates"><span id="rate-down" class="down">↓ —</span><span id="rate-up" class="up">↑ —</span></span></button>
  <div id="detail" class="seg" role="group" aria-label="How much detail">
    <button type="button" data-detail="simple" aria-pressed="true">Simple</button>
    <button type="button" data-detail="advanced" aria-pressed="false">Advanced</button></div>
  <button id="status" class="pill warn"><span class="dot"></span><span id="status-text">Starting…</span></button>
  <button id="power" class="icon-btn" aria-label="Sign out" data-icon="power"></button>
</header>
<nav id="side" aria-label="Pages"></nav>
<main id="main">
  <section id="list" aria-label="List" hidden></section>
  <div id="center">
  <div id="pagebar"><button type="button" id="up" class="icon-btn" aria-label="Back to the list" data-icon="back" hidden></button>
    <h1 id="pagetitle">ZeroNode</h1>
    <button type="button" id="details-btn" hidden aria-expanded="false" aria-controls="details">ⓘ Details</button></div>
  <div id="bulk" role="toolbar" aria-label="Selected files" hidden></div>
  <div id="watchbar" role="region" aria-label="Watch together" aria-live="polite" hidden></div>
  <iframe id="view" title="Page"></iframe>
  <form id="composer" hidden>
    <button type="button" id="attach" class="icon-btn" aria-label="Send a file" data-icon="attach"></button>
    <button type="button" id="emoji" class="icon-btn" aria-label="Emoji">😊</button>
    <button type="button" id="stickers" class="icon-btn" aria-label="Stickers" title="Stickers" aria-controls="stickerpanel" aria-expanded="false">🏷</button>
    <button type="button" id="gif" class="icon-btn" aria-label="Search GIFs (KLIPY)" title="Search GIFs (KLIPY)" aria-controls="gifs" aria-expanded="false"><b class="gif-mark">GIF</b></button>
    <label for="msg" class="sr">Message</label>
    <textarea id="msg" rows="1" placeholder="Message — Enter sends, Shift+Enter makes a new line. Drop files here to send them."></textarea>
    <button type="button" id="voice-cancel" class="icon-btn" aria-label="Throw the recording away" title="Throw it away" hidden>✕</button>
    <button type="button" id="voice" class="icon-btn" aria-label="Record a voice message" title="Record a voice message (click again to send)">🎤</button>
    <button type="button" id="later" class="icon-btn" aria-label="Send later" title="Send later">⏱</button>
    <button type="submit" id="send" class="primary">Send</button>
  </form>
  </div>
  <aside id="details" aria-label="Details" hidden>
    <div class="details-head"><h2 id="details-title">Details</h2>
      <button type="button" id="details-close" class="icon-btn" aria-label="Close the details" data-icon="close"></button></div>
    <iframe id="dview" title="Details"></iframe>
  </aside>
</main>
<nav id="tabs" aria-label="Main"></nav>
<div id="install" role="region" aria-label="Install ZeroNode" hidden></div>
<section id="traffic" class="panel" role="dialog" aria-modal="false" aria-labelledby="traffic-title" hidden>
  <div class="panel-head"><h2 id="traffic-title">Network traffic</h2>
    <button type="button" id="traffic-close" class="icon-btn" aria-label="Close" data-icon="close"></button></div>
  <div class="traffic-now"><span class="down" id="t-down">↓ —</span><span class="up" id="t-up">↑ —</span><span class="muted" id="t-today"></span></div>
  <svg id="t-chart" viewBox="0 0 600 140" preserveAspectRatio="none" role="img" aria-label="Download and upload over the last 10 minutes">
    <path id="t-area" class="area" d=""/><polyline id="t-line-down" class="down" points=""/><polyline id="t-line-up" class="up" points=""/></svg>
  <div class="legend"><span><i class="sw down"></i>download</span><span><i class="sw up"></i>upload</span><span class="muted">last 10 minutes · everything goes through Tor</span></div>
  <h3>Where it goes today</h3><div id="t-cats"></div>
</section>
<div id="lightbox" role="dialog" aria-modal="true" aria-label="Picture" hidden>
  <div id="lb-stage"><img id="lb-img" alt="" draggable="false"></div>
  <div id="lb-bar"><span id="lb-caption"></span>
    <span class="lb-tools">
      <button type="button" id="lb-prev" aria-label="Previous picture" title="Previous (←)">‹</button>
      <button type="button" id="lb-next" aria-label="Next picture" title="Next (→)">›</button>
      <button type="button" id="lb-out" aria-label="Zoom out" title="Zoom out (−)">−</button>
      <button type="button" id="lb-zoom" aria-label="Fit to the window, or actual size" title="Fit / actual size (0)">100%</button>
      <button type="button" id="lb-in" aria-label="Zoom in" title="Zoom in (+)">+</button>
      <button type="button" id="lb-close" aria-label="Close" title="Close (Esc)">✕</button>
    </span></div>
</div>
<section id="stickerpanel" class="panel" role="dialog" aria-modal="false" aria-labelledby="stk-title" hidden>
  <div class="panel-head"><h2 id="stk-title">Stickers</h2>
    <button type="button" id="stk-close" class="icon-btn" aria-label="Close" data-icon="close"></button></div>
  <label for="stkq" class="sr">Search stickers</label>
  <input id="stkq" type="search" placeholder="Search stickers by name" autocomplete="off" spellcheck="false">
  <div id="stktabs" role="tablist" aria-label="Sticker packs"></div>
  <div id="stkgrid" role="tabpanel" aria-live="polite"></div>
  <div class="gif-foot"><button type="button" id="stkadd">＋ Add stickers</button>
    <button type="button" id="stkmanage">Manage…</button></div>
</section>
<section id="gifs" class="panel" role="dialog" aria-modal="false" aria-labelledby="gifs-title" hidden>
  <div class="panel-head"><h2 id="gifs-title">GIFs</h2>
    <button type="button" id="gifs-close" class="icon-btn" aria-label="Close" data-icon="close"></button></div>
  <label for="gifq" class="sr">Search GIFs</label>
  <input id="gifq" type="search" placeholder="Search GIFs" autocomplete="off" spellcheck="false">
  <div id="gifgrid" aria-live="polite"></div>
  <div class="gif-foot"><button type="button" id="gifmore" hidden>More</button>
    <span class="muted small">Powered by <b>KLIPY</b> · searched through Tor</span>
    <button type="button" id="gifmanage">Manage…</button></div>
</section>
<div id="toasts" aria-live="polite"></div>
<div id="modal" hidden><form id="mform" role="dialog" aria-modal="true" aria-labelledby="mtitle"><h3 id="mtitle"></h3><p id="mtext"></p><div id="mfields"></div>
<div class="mbuttons"><button type="button" id="mcancel">Cancel</button><button type="submit" id="mok" class="primary">OK</button></div>
</form></div><input type="file" id="filepick" hidden><script src="/app.js"></script></body></html>
"""

THEME_CSS = """:root,[data-theme="dark"]{--bg:#0E1116;--panel:#151A21;--raised:#1C232D;--sunken:#0B0E13;--line:#263040;--line-soft:#1F2733;
--text:#E7ECF3;--soft:#C9D2DF;--muted:#9AA6B8;--accent:#3B82F6;--accent-ink:#FFFFFF;--accent-text:#7DB2FF;--select:#1E2A3D;
--ok:#4ADE80;--ok-ink:#7EE2A8;--ok-bg:#12261C;--ok-line:#1F5136;--warn:#F5B84B;--warn-ink:#F5C46B;--warn-bg:#2A2113;--warn-line:#5C4520;
--err:#FF6B6B;--err-ink:#FF9DAA;--err-bg:#2A1519;--err-line:#6B2B36;--down:#5B9CFF;--up:#F5B84B;--focus:#7DB2FF;--shadow:0 10px 30px #0009}
[data-theme="light"]{--bg:#F5F7FB;--panel:#FFFFFF;--raised:#EEF1F6;--sunken:#E8ECF3;--line:#D5DBE5;--line-soft:#E4E8EF;
--text:#141821;--soft:#2E3645;--muted:#5A6478;--accent:#2563EB;--accent-ink:#FFFFFF;--accent-text:#1D4ED8;--select:#E3ECFD;
--ok:#16A34A;--ok-ink:#166534;--ok-bg:#E8F7EE;--ok-line:#A7DDB9;--warn:#B45309;--warn-ink:#92400E;--warn-bg:#FDF3E1;--warn-line:#EBCB93;
--err:#DC2626;--err-ink:#991B1B;--err-bg:#FDECEC;--err-line:#F1B5B5;--down:#2563EB;--up:#C2410C;--focus:#1D4ED8;--shadow:0 10px 30px #0002}
[data-theme="contrast"]{--bg:#000000;--panel:#000000;--raised:#111111;--sunken:#000000;--line:#FFFFFF;--line-soft:#8A8A8A;
--text:#FFFFFF;--soft:#FFFFFF;--muted:#E0E0E0;--accent:#FFD400;--accent-ink:#000000;--accent-text:#FFD400;--select:#333300;
--ok:#5CFF8A;--ok-ink:#5CFF8A;--ok-bg:#000000;--ok-line:#5CFF8A;--warn:#FFD400;--warn-ink:#FFD400;--warn-bg:#000000;--warn-line:#FFD400;
--err:#FF6B6B;--err-ink:#FF9D9D;--err-bg:#000000;--err-line:#FF6B6B;--down:#66B2FF;--up:#FFD400;--focus:#FFD400;--shadow:none}
"""

# Accent colours (Settings → Layout & look): (accent, text on it, links/highlights, selection) for dark and light.
ACCENTS = {
    "blue": (("#3B82F6", "#FFFFFF", "#7DB2FF", "#1E2A3D"), ("#2563EB", "#FFFFFF", "#1D4ED8", "#E3ECFD")),
    "violet": (("#8B5CF6", "#FFFFFF", "#B9A2FF", "#2A2142"), ("#7C3AED", "#FFFFFF", "#6D28D9", "#EFE7FE")),
    "green": (("#22A55B", "#FFFFFF", "#6EDC9A", "#183126"), ("#15803D", "#FFFFFF", "#166534", "#E3F4E9")),
    "teal": (("#2DD4BF", "#042F2A", "#5EEAD4", "#12302D"), ("#0F766E", "#FFFFFF", "#0F766E", "#E0F5F2")),
    "orange": (("#F59E0B", "#1F1300", "#FBBF5A", "#33260F"), ("#C2410C", "#FFFFFF", "#B13A0A", "#FDEBDD")),
    "pink": (("#EC4899", "#FFFFFF", "#F9A8D4", "#3A1A2C"), ("#DB2777", "#FFFFFF", "#BE185D", "#FCE7F3")),
    "red": (("#EF4444", "#FFFFFF", "#FCA5A5", "#3A1A1C"), ("#DC2626", "#FFFFFF", "#B91C1C", "#FDECEC")),
}


def _look_css() -> str:
    """The parts of the theme that depend on your choices: "like my computer", the accent colour, the font."""
    light = THEME_CSS.split('[data-theme="light"]{', 1)[1].split("}", 1)[0]

    def tokens(v: tuple[str, str, str, str]) -> str:
        return f"--accent:{v[0]};--accent-ink:{v[1]};--accent-text:{v[2]};--select:{v[3]};--focus:{v[2]}"

    out = ['@media (prefers-color-scheme: light){[data-theme="system"]{' + light + "}}"]
    for name, (dark, bright) in ACCENTS.items():
        if name == "blue":
            continue
        out.append(f'[data-accent="{name}"]{{{tokens(dark)}}}')
        out.append(f'[data-theme="light"][data-accent="{name}"]{{{tokens(bright)}}}')
        out.append(f'@media (prefers-color-scheme: light){{[data-theme="system"][data-accent="{name}"]{{{tokens(bright)}}}}}')
    out.append('[data-theme="contrast"][data-accent]{--accent:#FFD400;--accent-ink:#000000;--accent-text:#FFD400;'
               "--select:#333300;--focus:#FFD400}")
    out.append(':root{--font:system-ui,"Segoe UI",-apple-system,Roboto,"Noto Sans",Ubuntu,Cantarell,sans-serif}'
               '[data-font="inter"]{--font:Inter,"Inter Variable",system-ui,"Segoe UI",Roboto,sans-serif}'
               '[data-font="readable"]{--font:"Atkinson Hyperlegible","Atkinson Hyperlegible Next",Verdana,Tahoma,'
               '"DejaVu Sans",sans-serif}')
    return "\n".join(out) + "\n"


THEME_CSS += _look_css()

APP_CSS = THEME_CSS + """*{box-sizing:border-box}html{font-size:100%}html,body{margin:0;height:100%;background:var(--bg);color:var(--text);
font:0.875rem/1.45 var(--font)}
svg{fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.sr{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.skip{position:absolute;left:-9999px;top:8px;z-index:20;background:var(--accent);color:var(--accent-ink);padding:8px 12px;border-radius:8px}
.skip:focus{left:8px}
:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
button{background:var(--raised);color:var(--text);border:1px solid var(--line);border-radius:10px;padding:0 14px;min-height:40px;
cursor:pointer;font:inherit}button:hover{border-color:var(--accent)}button.primary{background:var(--accent);color:var(--accent-ink);
border-color:var(--accent);font-weight:600}button:disabled{opacity:.5;cursor:default}
input,textarea,select{background:var(--sunken);color:var(--text);border:1px solid var(--line);border-radius:10px;padding:8px 11px;font:inherit}
input:focus,textarea:focus{border-color:var(--accent);outline:none}
.icon-btn{width:40px;min-width:40px;padding:0;display:inline-flex;align-items:center;justify-content:center;background:transparent;border-color:transparent}
.icon-btn:hover{background:var(--raised);border-color:var(--line)}
.muted{color:var(--muted)}.small{font-size:.8rem}.err{color:var(--err-ink);min-height:1em}
a{color:var(--accent-text)}
body:not(.login){display:grid;grid-template-columns:240px 1fr;grid-template-rows:auto 1fr;height:100vh;overflow:hidden}
body.rail:not(.login),body.listmode:not(.login):not(.wide){grid-template-columns:72px 1fr}
#top{grid-column:1/3;display:flex;gap:8px;align-items:center;padding:8px 12px;background:var(--panel);border-bottom:1px solid var(--line);min-width:0}
.brand{display:flex;align-items:center;gap:8px;font-weight:700;font-size:1rem;color:var(--text);padding-right:6px}
.brand svg{color:var(--accent-text)}.brand.big{font-size:1.4rem;margin-bottom:4px}
.navbtns{display:flex;gap:2px}
.omni{flex:1 1 280px;min-width:0;display:flex;align-items:center;gap:8px;height:40px;padding:0 12px;background:var(--sunken);
border:1px solid var(--line);border-radius:10px;color:var(--muted)}.omni:focus-within{border-color:var(--accent)}
.omni input{flex:1;min-width:0;border:0;background:transparent;padding:0;height:38px}.omni input:focus{outline:none}
kbd{font:inherit;font-size:.72rem;color:var(--muted);border:1px solid var(--line);border-radius:6px;padding:1px 6px}
.meter{display:flex;align-items:center;gap:8px;background:var(--sunken);padding:0 10px;font-size:.75rem}
.meter .rates{display:flex;flex-direction:column;line-height:1.15;text-align:left;min-width:74px}
.down{color:var(--down);stroke:var(--down)}.up{color:var(--up);stroke:var(--up)}
polyline.down,polyline.up{fill:none;stroke-width:2}
.seg{display:flex;background:var(--sunken);border:1px solid var(--line);border-radius:10px;padding:3px;gap:2px}
.seg button{min-height:32px;border:0;background:transparent;color:var(--muted);padding:0 12px;border-radius:7px}
.seg button[aria-pressed="true"]{background:var(--select);color:var(--text);font-weight:600}
.pill{display:flex;align-items:center;gap:8px;border-radius:20px;font-weight:600;white-space:nowrap}
.pill .dot{width:8px;height:8px;border-radius:4px;background:currentColor}
.pill.ok{background:var(--ok-bg);border-color:var(--ok-line);color:var(--ok-ink)}
.pill.warn{background:var(--warn-bg);border-color:var(--warn-line);color:var(--warn-ink)}
.pill.err{background:var(--err-bg);border-color:var(--err-line);color:var(--err-ink)}
#side{overflow:auto;background:var(--panel);border-right:1px solid var(--line);padding:10px 6px;display:flex;flex-direction:column}
#side ul{list-style:none;margin:0;padding:0}#side ul.bottom{margin-top:auto;padding-top:10px;border-top:1px solid var(--line-soft)}
#side .row{display:flex;align-items:center;gap:2px}
#side .depth1{padding-left:14px}#side .depth2{padding-left:28px}#side .depth3{padding-left:42px}
#side .twisty{width:24px;min-width:24px;height:28px;min-height:28px;padding:0;border:0;background:transparent;color:var(--muted);
border-radius:6px;display:inline-flex;align-items:center;justify-content:center}
#side .twisty:hover{background:var(--raised);color:var(--text)}
#side .twisty svg{transition:transform .15s}#side .twisty[aria-expanded="true"] svg{transform:rotate(90deg)}
#side .twisty-space{width:24px;flex:0 0 24px}
#side a{flex:1;min-width:0;display:flex;align-items:center;gap:10px;min-height:40px;padding:0 10px;border-radius:10px;color:var(--soft);
text-decoration:none;white-space:nowrap;overflow:hidden}
#side ul ul a{min-height:34px;font-size:.85rem}
#side a:hover{background:var(--raised)}#side a.on{background:var(--select);color:var(--text);font-weight:600}
#side a.on .ico{color:var(--accent-text)}
#side a .label{overflow:hidden;text-overflow:ellipsis}
#side li.section{margin-top:10px}#side .section-title{font-size:.7rem;font-weight:700;letter-spacing:.06em;
text-transform:uppercase;color:var(--muted);padding:6px 12px 4px 36px}
#side li.section a{min-height:36px;font-size:.88rem}
#side a.section-title{min-height:0;display:block;border-radius:6px;text-decoration:none}#side a.section-title:hover{color:var(--text)}
#side a.section-title.on{background:transparent;color:var(--accent-text)}
#side a.navact{color:var(--muted)}#side a.navact .ico{color:var(--accent-text)}
.list-head .avatar{width:34px;height:34px;flex:0 0 34px;border-radius:10px}
a.chan{display:flex;align-items:center;gap:10px;min-height:36px;padding:0 12px;margin:1px 8px;border-radius:9px;color:var(--soft);text-decoration:none}
a.chan:hover{background:var(--raised)}a.chan.on{background:var(--select);color:var(--text);font-weight:600}
a.chan .hash{width:18px;text-align:center;color:var(--muted);font-weight:700}
.chan-add{margin-left:auto;width:28px;min-width:28px;min-height:28px;height:28px;color:var(--muted)}
.chan-sec{display:flex;align-items:center;min-height:30px;font-size:.7rem;font-weight:700;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);padding:14px 20px 4px}
#side .note{margin-left:auto;color:var(--muted);font-size:.75rem}
[data-density="compact"] #side a{min-height:32px}[data-density="compact"] #side ul ul a,[data-density="compact"] #side li.section a{min-height:28px}
[data-density="compact"] a.conv{padding:6px 14px}[data-density="compact"] a.conv .avatar{width:32px;height:32px;flex-basis:32px}
[data-density="compact"] a.chan,[data-density="compact"] a.setlink{min-height:30px}[data-density="compact"] #pagebar{min-height:42px;padding:4px 18px}
[data-density="compact"] #top{padding:5px 10px}
#side .count{margin-left:auto;background:var(--accent);color:var(--accent-ink);border-radius:10px;padding:0 7px;font-size:.72rem;font-weight:700}
.avatar{position:relative;width:22px;height:22px;flex:0 0 22px;border-radius:11px;background:var(--raised);border:1px solid var(--line);
display:inline-flex;align-items:center;justify-content:center;font-size:.68rem;font-weight:700;color:var(--text)}
.avatar.sq{border-radius:6px}
.presence{position:absolute;right:-3px;bottom:-3px;width:10px;height:10px;border-radius:5px;border:2px solid var(--panel)}
.presence.on,.statedot.on{background:var(--ok)}.presence.off,.statedot.off{background:var(--muted)}
.statedot{width:8px;height:8px;flex:0 0 8px;border-radius:4px;margin:0 7px}
.hash{width:22px;flex:0 0 22px;text-align:center;color:var(--muted);font-weight:700}
body.rail #side .twisty,body.rail #side .twisty-space,body.rail #side ul ul,body.rail #side a .label,
body.listmode:not(.wide) #side .twisty,body.listmode:not(.wide) #side .twisty-space,body.listmode:not(.wide) #side ul ul,
body.listmode:not(.wide) #side a .label,body.rail #side .note,body.listmode:not(.wide) #side .note{display:none}
body.rail #side .section-title,body.listmode:not(.wide) #side .section-title{font-size:0;padding:0;margin:4px 14px;border-top:1px solid var(--line-soft)}
body.rail #side a,body.listmode:not(.wide) #side a{justify-content:center;padding:0}
body.rail #side .count,body.listmode:not(.wide) #side .count{position:absolute;margin:0 0 22px 26px;padding:0 5px}
main{display:flex;flex-direction:row;min-height:0;min-width:0}
#center{flex:1;display:flex;flex-direction:column;min-width:0;min-height:0}
#list{flex:0 0 300px;display:flex;flex-direction:column;background:var(--panel);border-right:1px solid var(--line);min-height:0;overflow:hidden}
#list[hidden],#details[hidden]{display:none}
.list-head{display:flex;align-items:center;gap:8px;padding:14px 14px 8px}.list-head h2{margin:0;font-size:1.15rem;flex:1}
.list-head a{font-size:.8rem;color:var(--muted);text-decoration:none}
.list-search{padding:0 14px 8px}.list-search input{width:100%}
.list-chips{display:flex;flex-wrap:wrap;gap:6px;padding:0 14px 10px}
.list-chips button{min-height:30px;padding:0 12px;border-radius:15px;font-size:.8rem;background:transparent;color:var(--soft)}
.list-chips button[aria-pressed="true"]{background:var(--select);color:var(--text);border-color:var(--accent);font-weight:600}
#listrows{overflow:auto;flex:1;padding-bottom:10px}
a.conv{display:flex;gap:10px;padding:10px 14px;color:var(--text);text-decoration:none;align-items:center}
a.conv:hover{background:var(--raised)}a.conv.on{background:var(--select)}
a.conv .avatar{width:40px;height:40px;flex:0 0 40px;border-radius:20px;font-size:1rem}a.conv .avatar.sq{border-radius:12px}
.conv-main{flex:1;min-width:0;display:flex;flex-direction:column}.conv-top{display:flex;gap:6px}
.conv-top b{flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-weight:600}
.conv-top time{color:var(--muted);font-size:.72rem;white-space:nowrap}
.conv-prev{color:var(--muted);font-size:.82rem;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
a.conv.unread .conv-prev{color:var(--soft)}a.conv .count{background:var(--accent);color:var(--accent-ink);border-radius:10px;padding:0 7px;font-size:.72rem;font-weight:700}
a.setlink{display:flex;align-items:center;gap:10px;min-height:42px;padding:0 14px;margin:1px 8px;border-radius:10px;color:var(--soft);text-decoration:none}
a.setlink:hover{background:var(--raised)}a.setlink.on{background:var(--select);color:var(--text);font-weight:600}
#details{flex:0 0 340px;display:flex;flex-direction:column;background:var(--panel);border-left:1px solid var(--line);min-height:0}
.details-head{display:flex;align-items:center;padding:8px 8px 8px 16px;border-bottom:1px solid var(--line)}
.details-head h2{margin:0;font-size:.95rem;flex:1;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#dview{flex:1;border:0;width:100%;background:var(--panel)}
#details-btn{min-height:32px;margin-left:auto;padding:0 12px;font-size:.82rem}
#details-btn[aria-expanded="true"]{background:var(--select);border-color:var(--accent)}
#bulk{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:8px 14px 0;padding:8px 12px;border-radius:12px;
background:var(--select);border:1px solid var(--accent)}#bulk[hidden]{display:none}
#watchbar{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin:8px 14px 0;padding:8px 12px;border-radius:12px;
background:var(--panel);border:1px solid var(--line)}#watchbar[hidden]{display:none}#watchbar.on{border-color:var(--accent);background:var(--select)}
#watchbar button{min-height:34px}#watchbar .grow{flex:1;min-width:180px}
#bulk button{min-height:34px}#bulk .danger{color:var(--err-ink);border-color:var(--err-line);background:var(--err-bg)}
#bulk .end{margin-left:auto;background:transparent;border-color:transparent;color:var(--muted)}
#pagebar{display:flex;align-items:center;gap:10px;padding:8px 18px;min-height:52px;border-bottom:1px solid var(--line)}
#pagetitle{margin:0;font-size:1rem;font-weight:600;color:var(--text);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#view{flex:1;border:0;width:100%;background:var(--bg)}
#composer{display:flex;gap:8px;align-items:flex-end;padding:10px 14px;border-top:1px solid var(--line);background:var(--panel)}
#composer[hidden]{display:none}#msg{flex:1;resize:none;max-height:180px;min-height:40px}
#composer.drag{outline:2px dashed var(--accent);outline-offset:-6px}
#gif .gif-mark{font-size:.72rem;letter-spacing:.02em;border:1.5px solid currentColor;border-radius:5px;padding:1px 4px}
#gifs{top:auto;bottom:84px;width:min(560px,calc(100vw - 28px));max-height:min(72vh,640px);display:flex;flex-direction:column;gap:10px}
#gifs[hidden]{display:none}#gifq{width:100%}
#gifgrid{overflow:auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(120px,1fr));gap:8px;min-height:120px}
#gifgrid .gifitem{padding:0;border:0;border-radius:8px;overflow:hidden;background:var(--raised);aspect-ratio:1;cursor:pointer}
#gifgrid .gifitem img{width:100%;height:100%;object-fit:cover;display:block}
#gifgrid .gifitem:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
#gifgrid p{grid-column:1/-1;margin:8px 2px}#gifgrid .gif-head{margin:4px 2px 0;font-size:.75rem;font-weight:600;
text-transform:uppercase;letter-spacing:.05em;color:var(--muted)}.gif-foot{display:flex;align-items:center;justify-content:space-between;gap:10px}
#lightbox{position:fixed;inset:0;z-index:60;background:rgba(0,0,0,.9);display:flex;flex-direction:column}
#lightbox[hidden]{display:none}
#lb-stage{flex:1;position:relative;overflow:hidden;touch-action:none;cursor:zoom-out}
#lb-stage.zoomed{cursor:grab}#lb-stage.dragging{cursor:grabbing}
#lb-img{position:absolute;left:0;top:0;transform-origin:0 0;max-width:none;max-height:none;user-select:none;
-webkit-user-select:none;cursor:zoom-in;image-rendering:auto}#lb-stage.zoomed #lb-img{cursor:inherit}
#lb-bar{display:flex;align-items:center;gap:10px;padding:8px 12px calc(8px + env(safe-area-inset-bottom, 0px));
color:#fff;background:rgba(0,0,0,.55)}
#lb-caption{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:.88rem;opacity:.85}
.lb-tools{display:flex;gap:6px;flex:none}
#lb-bar button{background:rgba(255,255,255,.14);border-color:transparent;color:#fff;min-width:40px;min-height:40px}
#lb-bar button:hover{background:rgba(255,255,255,.24)}#lb-zoom{min-width:66px;font-variant-numeric:tabular-nums}
#lb-bar button[hidden]{display:none}
#stickerpanel{top:auto;bottom:84px;width:min(560px,calc(100vw - 28px));max-height:min(72vh,640px);display:flex;flex-direction:column;gap:10px}
#stickerpanel[hidden]{display:none}#stkq{width:100%}
#stktabs{display:flex;gap:6px;overflow-x:auto;padding-bottom:2px;flex:none}
#stktabs button{white-space:nowrap;min-height:32px;border-radius:16px;padding:0 12px}
#stktabs button[aria-selected="true"]{background:var(--select);border-color:var(--accent);font-weight:600}
#stkgrid{overflow:auto;display:grid;grid-template-columns:repeat(auto-fill,minmax(84px,1fr));gap:8px;min-height:110px}
#stkgrid .stk{padding:4px;border:0;border-radius:10px;background:transparent;aspect-ratio:1;cursor:pointer;display:flex;
align-items:center;justify-content:center}#stkgrid .stk:hover{background:var(--raised)}
#stkgrid .stk img{max-width:100%;max-height:100%;object-fit:contain}
#stkgrid .stk:focus-visible{outline:2px solid var(--accent);outline-offset:2px}#stkgrid p{grid-column:1/-1;margin:8px 2px}
#voice.rec{width:auto;padding:0 10px;color:#fff;background:#d93a3a;border-color:#d93a3a;font-variant-numeric:tabular-nums}
#composer.recording #msg{opacity:.5}
#tabs{display:none}
.panel{position:fixed;top:64px;right:14px;width:min(640px,94vw);background:var(--panel);border:1px solid var(--line);border-radius:14px;
padding:16px 18px;box-shadow:var(--shadow);z-index:8}
.panel[hidden]{display:none}.panel-head{display:flex;align-items:center}.panel h2{margin:0;font-size:1rem}
.panel h3{margin:14px 0 6px;font-size:.8rem;color:var(--muted);text-transform:uppercase;letter-spacing:.05em}
.traffic-now{display:flex;flex-wrap:wrap;gap:16px;align-items:baseline;margin:6px 0 10px;font-weight:600;font-size:1rem}
.traffic-now .muted{font-weight:400;font-size:.8rem}
#t-chart{width:100%;height:140px;background:var(--sunken);border-radius:10px}#t-chart .area{fill:var(--down);fill-opacity:.16;stroke:none}
.legend{display:flex;flex-wrap:wrap;gap:14px;font-size:.78rem;margin-top:6px}.sw{display:inline-block;width:10px;height:10px;border-radius:2px;
margin-right:6px;background:currentColor}
.cat{display:grid;grid-template-columns:150px 1fr 110px;gap:10px;align-items:center;font-size:.82rem;margin:5px 0}
.bar{height:8px;background:var(--line);border-radius:4px;overflow:hidden}.bar i{display:block;height:8px;background:var(--down)}
#toasts{position:fixed;right:14px;bottom:76px;display:flex;flex-direction:column;gap:6px;max-width:min(460px,90vw);z-index:9}
.toast{background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--accent);padding:9px 12px;border-radius:8px;
box-shadow:var(--shadow);overflow-wrap:anywhere}.toast.err{border-left-color:var(--err)}.toast.ok{border-left-color:var(--ok)}
#modal{position:fixed;inset:0;background:#000a;display:flex;align-items:center;justify-content:center;z-index:10}
#modal[hidden]{display:none}#mform{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:18px;width:min(560px,94vw);
max-height:90vh;overflow:auto;box-shadow:var(--shadow)}#mform h3{margin:0 0 6px;font-size:1.05rem}
#mfields input,#mfields textarea{width:100%;margin:6px 0}#mfields textarea{min-height:180px}
.mbuttons{display:flex;justify-content:flex-end;gap:8px;margin-top:12px}
button.choice{display:flex;flex-direction:column;align-items:flex-start;gap:2px;width:100%;text-align:left;padding:10px 14px;margin:6px 0;min-height:48px}
button.choice.danger b{color:var(--err-ink)}
.choice-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(56px,1fr));gap:6px;max-height:55vh;overflow:auto}
.choice-grid button.choice{margin:0;align-items:center;justify-content:center;padding:6px;font-size:1.4rem;min-height:56px}
.choice-grid button.choice b{font-weight:400}.choice-grid img{max-width:72px;max-height:72px}
label.field{display:flex;flex-direction:column;gap:4px;margin:10px 0;color:var(--muted);font-size:.82rem}
label.field select,label.field input{width:100%}.checks{display:flex;flex-direction:column;gap:6px;color:var(--text);font-size:.9rem;max-height:40vh;overflow:auto}
img.preview{max-width:100%;border-radius:10px;background:#fff}pre.preview{max-height:60vh;overflow:auto;background:var(--sunken);padding:12px;border-radius:10px;white-space:pre-wrap;color:var(--text)}
body.login{display:flex;align-items:center;justify-content:center;height:100vh}
.card-login{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:26px;width:min(380px,92vw)}
.card-login input{width:100%;margin:8px 0 12px}.card-login button{width:100%}
@media (max-width:760px){
 body:not(.login),body.rail:not(.login),body.listmode:not(.login):not(.wide){grid-template-columns:1fr;grid-template-rows:auto 1fr auto}
 #top{flex-wrap:wrap}.navbtns,kbd,.meter .rates,.brand span,.seg{display:none}.omni{order:9;flex-basis:100%}
 #side{display:none;position:fixed;top:0;bottom:0;left:0;width:260px;z-index:12;box-shadow:var(--shadow)}
 body.menu-open #side{display:flex}
 #list{display:none!important}
 body.phone-list #list:not([hidden]){display:flex!important;flex:1;border-right:0}body.phone-list #center{display:none}
 #top{padding-top:max(6px,env(safe-area-inset-top));padding-left:max(10px,env(safe-area-inset-left));padding-right:max(10px,env(safe-area-inset-right))}
 #pagebar{padding-left:8px}#up:not([hidden]){display:inline-flex}
 a.conv{padding:12px 16px}a.conv .avatar{width:48px;height:48px;flex-basis:48px;border-radius:24px}a.conv .avatar.sq{border-radius:14px}
 .list-head h2{font-size:1.5rem}#details:not([hidden]){position:fixed;inset:0;z-index:11}
 #install:not([hidden]){display:flex;position:fixed;left:12px;right:12px;bottom:calc(72px + env(safe-area-inset-bottom));z-index:13}
 #tabs a .count{position:absolute;margin:-26px 0 0 26px;background:var(--accent);color:var(--accent-ink);border-radius:10px;
 padding:0 6px;font-size:.68rem;font-weight:700}
 #tabs{display:flex;grid-column:1/-1;background:var(--panel);border-top:1px solid var(--line);padding:4px 4px calc(4px + env(safe-area-inset-bottom))}
 #tabs a{flex:1;display:flex;flex-direction:column;align-items:center;gap:2px;min-height:52px;justify-content:center;color:var(--soft);
 text-decoration:none;font-size:.7rem;border-radius:10px}#tabs a.on{color:var(--accent-text);font-weight:600}
}
#up{display:none}
#install{align-items:center;gap:12px;padding:12px 14px;border-radius:14px;background:var(--select);border:1px solid var(--accent);
box-shadow:var(--shadow)}#install[hidden]{display:none}#install .grow{flex:1;font-size:.85rem}#install b{display:block;font-size:.95rem}
#profile{display:flex;align-items:center;gap:10px;width:100%;margin-top:8px;padding:8px;border-radius:10px;border:1px solid var(--line-soft);
background:transparent;color:var(--text);text-align:left;line-height:1.2;min-height:48px}
#profile:hover:not(:disabled){background:var(--raised)}#profile:disabled{opacity:1;cursor:default}
#profile .avatar{flex:none;width:30px;height:30px;border-radius:15px;display:inline-flex;align-items:center;justify-content:center;
background:var(--accent);color:#fff}#profile .label{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#profile .swap{color:var(--muted)}
body.rail #profile .label,body.rail #profile .swap,body.listmode:not(.wide) #profile .label,
body.listmode:not(.wide) #profile .swap{display:none}body.rail #profile,body.listmode:not(.wide) #profile{justify-content:center;padding:6px 0}
#side .server-note{margin:10px 8px 0;padding:10px 12px;border-radius:10px;background:var(--raised);color:var(--muted);font-size:.78rem}
body.rail #side .server-note,body.listmode:not(.wide) #side .server-note{display:none}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
"""

# Installing the web interface as an app on a phone. The service worker caches NOTHING — chats and files stay on your
# ZeroNode — it only shows a friendly page when ZeroNode can't be reached (away from home, VPN off).
MANIFEST_JSON = """{"name": "ZeroNode", "short_name": "ZeroNode", "start_url": "/", "scope": "/", "display": "standalone",
"background_color": "#0E1116", "theme_color": "#0E1116", "description": "Private chats, groups and file sharing through Tor.",
"icons": [{"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
{"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"},
{"src": "/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}"""

SERVICE_WORKER_JS = r""""use strict";
// ZeroNode: makes the web interface installable. It stores nothing — everything comes from your ZeroNode each time.
const OFFLINE = '<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
  + '<title>ZeroNode</title><body style="margin:0;background:#0E1116;color:#E7ECF3;font:16px/1.5 system-ui,sans-serif;'
  + 'padding:48px 24px"><h1 style="font-size:22px">Your ZeroNode isn\'t reachable</h1><p>Are you at home, or is your VPN '
  + 'on? The web interface only works in your home network. Your chats are safe on your ZeroNode.</p>'
  + '<p><a style="color:#7DB2FF" href="/">Try again</a></p>';
self.addEventListener("install", () => self.skipWaiting());
self.addEventListener("activate", (e) => e.waitUntil(self.clients.claim()));
self.addEventListener("fetch", (e) => {
  if (e.request.mode !== "navigate") return;   // everything else: straight to ZeroNode, as without it
  e.respondWith(fetch(e.request).catch(() => new Response(OFFLINE, {headers: {"Content-Type": "text/html; charset=utf-8"}})));
});
"""

APP_JS = r""""use strict";
const $ = (id) => document.getElementById(id);
const frame = $("view");
// Anything that goes wrong in here is printed in ZeroNode's terminal / log (so it can be fixed, not guessed at).
function reportError(text) {
  try {
    fetch("/api/clienterror", {method: "POST", headers: {"Content-Type": "application/json", "X-ZN-CSRF": csrf || ""},
      body: JSON.stringify({message: String(text).slice(0, 600)})});
  } catch (e) { /* nothing else to do */ }
}
window.addEventListener("error", (e) => reportError((e.message || "error") + " @ " + (e.filename || "") + ":" + (e.lineno || 0)));
window.addEventListener("unhandledrejection", (e) => reportError("promise: " + ((e.reason && (e.reason.stack || e.reason.message)) || e.reason)));
let csrf = "", iid = "home", digest = "", back = [], fwd = [], busy = false, composerOn = false, local = false;
let navItems = [];
let canPick = false;   // the app's own window can open the system's file dialog
let profiles = [];     // 👤 your profiles (separate identities); switching restarts ZeroNode
let deviceName = "";   // this ZeroNode's name (shown to browsers on other devices)

// -- icons (simple stroke drawings, 24x24) ----------------------------------------------------------------------
const ICONS = {
  menu: "M4 6h16M4 12h16M4 18h16", back: "M15 18l-6-6 6-6", forward: "M9 6l6 6-6 6",
  reload: "M20 11a8 8 0 1 0-2.3 5.7M20 4v7h-7", search: "M11 18a7 7 0 1 1 0-14 7 7 0 0 1 0 14zM20 20l-4-4",
  power: "M12 3v9M6.3 6.3a8 8 0 1 0 11.4 0", close: "M6 6l12 12M18 6L6 18",
  attach: "M21 11.5l-8.6 8.6a5 5 0 0 1-7.1-7.1l8.6-8.6a3.3 3.3 0 0 1 4.7 4.7l-8.6 8.6a1.7 1.7 0 0 1-2.4-2.4l7.9-7.9",
  home: "M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6H9v6H4a1 1 0 0 1-1-1z",
  directory: "M11 18a7 7 0 1 1 0-14 7 7 0 0 1 0 14zM20 20l-4-4",
  chats: "M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.4A8 8 0 1 1 21 12z",
  inbox: "M6 8a6 6 0 0 1 12 0c0 7 3 8 3 8H3s3-1 3-8M10 20a2 2 0 0 0 4 0",
  friends: "M9 11.5a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM2.5 20a6.5 6.5 0 0 1 13 0M16 4.5a3.5 3.5 0 0 1 0 7M18 14a6 6 0 0 1 3.5 6",
  peers: "M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1",
  global_index: "M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z",
  transfers: "M7 4v16M3 16l4 4 4-4M17 20V4M13 8l4-4 4 4",
  shared_with_me: "M12 3v12M7 10l5 5 5-5M4 19h16",
  sites: "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18",
  groups_root: "M17 20v-1a4 4 0 0 0-4-4H7a4 4 0 0 0-4 4v1M10 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM21 20v-1a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8",
  settings: "M12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-2.8 1.2V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-2.9-1.2l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1A1.7 1.7 0 0 0 3 14H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.2-2.9l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1A1.7 1.7 0 0 0 10 3.1V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 2.9 1.2l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1A1.7 1.7 0 0 0 21 10h0a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z",
  help: "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM9.1 9a3 3 0 0 1 5.8 1c0 2-3 3-3 3M12 17h.01",
  more: "M5 12h.01M12 12h.01M19 12h.01",
  chevron: "M9 6l6 6-6 6",
  forum: "M4 5h16v11H8l-4 4z", notes: "M6 3h9l4 4v14H6zM9 12h7M9 16h7",
  tasks: "M4 6l2 2 4-4M4 14l2 2 4-4M13 6h7M13 14h7",
  settings_identity: "M3 5h18v14H3zM8 11a2 2 0 1 0 0-4 2 2 0 0 0 0 4zM5 16a3 3 0 0 1 6 0M14 9h4M14 13h4",
  settings_privacy: "M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6z",
  settings_network: "M2 9a15 15 0 0 1 20 0M5 12.5a10 10 0 0 1 14 0M8.5 16a5 5 0 0 1 7 0M12 19.5h.01",
  settings_updates: "M12 19V5M5 12l7-7 7 7",
  settings_appearance: "M12 21a9 9 0 1 1 9-9c0 2-1.5 3-3 3h-2a2 2 0 0 0-1 3.7c.6.5.5 2.3-3 2.3zM7.5 11h.01M10 7h.01M15 7.5h.01",
  settings_doctor: "M3 12h4l3-8 4 16 3-8h4",
  settings_usage: "M4 20V10M10 20V4M16 20v-7M22 20H2",
  settings_notifications: "M6 8a6 6 0 0 1 12 0c0 7 3 8 3 8H3s3-1 3-8M10 20a2 2 0 0 0 4 0",
  settings_files: "M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2zM12 10v6M9 13l3 3 3-3",
  settings_web: "M3 4h18v12H3zM8 20h8M12 16v4",
  settings_stickers: "M4 4h12l4 4v12H4zM16 4v4h4M9 13h.01M15 13h.01M9 16.5c1.7 1.3 4.3 1.3 6 0",
  settings_gifs: "M3 5h18v14H3zM8 10H6.5v4H8v-1.5M11 10v4M14 14v-4h2.5M14 12h2",
  plus: "M12 5v14M5 12h14",
  admin: "M12 3l8 3v6c0 4.5-3.4 8.3-8 9-4.6-.7-8-4.5-8-9V6zM9 12l2 2 4-4",
};
function icon(name, size) {
  const d = ICONS[name] || ICONS.more;
  return `<svg class="ico" viewBox="0 0 24 24" width="${size || 20}" height="${size || 20}" aria-hidden="true"><path d="${d}"/></svg>`;
}
for (const el of document.querySelectorAll("[data-icon]")) el.innerHTML = icon(el.dataset.icon);

// -- talking to ZeroNode -----------------------------------------------------------------------------------------
async function api(path, body) {
  const opts = body === undefined ? {} : {method: "POST", body: JSON.stringify(body),
    headers: {"Content-Type": "application/json", "X-ZN-CSRF": csrf}};
  const r = await fetch(path, opts);
  if (r.status === 401) { location.reload(); throw new Error("signed out"); }
  return r.json();
}

function toast(tag, text) {
  const el = document.createElement("div");
  el.className = "toast " + (tag === "err" ? "err" : tag === "ok" ? "ok" : "");
  el.textContent = text;
  $("toasts").append(el);
  setTimeout(() => el.remove(), tag === "err" ? 9000 : 5000);
}

function frameDoc() { try { return frame.contentDocument; } catch (e) { return null; } }

function setMeta(p) {
  $("pagetitle").textContent = p.title || "";
  document.title = (p.unread ? "(" + p.unread + ") " : "") + (p.title || "ZeroNode") + " — ZeroNode";
  composerOn = !!p.composer; $("composer").hidden = !composerOn;
  markNav();
}

// WebKitGTK (the Linux window) sometimes leaves a frame that was just loaded and scrolled unpainted — the chat looked
// gone until you scrolled. So: a refresh of the same page swaps its content in place (no reload, no blank frame),
// and after a real load the frame gets a nudge that makes it paint.
let frameIid = "";   // the page the frame shows now ("" while one is loading)
function repaintFrame(d) {
  const b = d && d.body; if (!b) return;
  b.style.transform = "translateZ(0)"; void b.offsetHeight;
  requestAnimationFrame(() => { b.style.transform = ""; void b.offsetHeight; });
}
function settleScroll(d, where) {   // where: "bottom" (a chat: the newest message) or a position
  const se = d.scrollingElement; if (!se) return;
  const apply = () => { se.scrollTop = where === "bottom" ? se.scrollHeight : where; };
  apply();
  requestAnimationFrame(() => { apply(); repaintFrame(d); });
  if (where === "bottom") {   // pictures that arrive later make the chat taller: stay at the newest message
    for (const img of Array.from(d.images)) if (!img.complete) img.addEventListener("load", () => {
      if (se.scrollHeight - se.scrollTop - se.clientHeight < 600) apply();
    }, {once: true});
  }
}
function mediaPlaying(d) { return !!d && Array.from(d.querySelectorAll("audio, video")).some((m) => !m.paused && !m.ended); }

async function refreshInPlace(doc, openIds, toBottom) {
  // the same page, newer: fetch it and swap the content into the frame that's already there
  const r = await fetch("/view?iid=" + encodeURIComponent(iid) + "&t=" + Date.now(), {credentials: "same-origin"});
  if (!r.ok || frameDoc() !== doc || frameIid !== iid) return false;
  const fresh = new DOMParser().parseFromString(await r.text(), "text/html");
  if (!fresh.body) return false;
  const se = doc.scrollingElement, y = se ? se.scrollTop : 0;
  const atBottom = !!se && se.scrollHeight - se.scrollTop - se.clientHeight < 80;
  const root = doc.documentElement;
  for (const a of Array.from(root.attributes)) if (!fresh.documentElement.hasAttribute(a.name)) root.removeAttribute(a.name);
  for (const a of Array.from(fresh.documentElement.attributes)) root.setAttribute(a.name, a.value);
  doc.body.replaceWith(doc.importNode(fresh.body, true));
  markPictures(doc);
  for (const id of openIds) { const el = doc.getElementById(id); if (el) el.open = true; }
  settleScroll(doc, composerOn && (atBottom || toBottom) ? "bottom" : y);
  enhanceFiles();
  return true;
}

async function loadPage(keepScroll, toBottom) {
  const p = await api("/api/page?iid=" + encodeURIComponent(iid));
  digest = p.digest || ""; iid = p.iid || iid; setMeta(p);
  const doc = frameDoc();
  const y = keepScroll && doc && doc.scrollingElement ? doc.scrollingElement.scrollTop : 0;
  // a refresh (new message …) keeps open sections open, e.g. a chat's "More"
  const openIds = keepScroll && doc ? Array.from(doc.querySelectorAll("details[open][id]")).map((x) => x.id) : [];
  if (keepScroll && !p.site && doc && doc.body && frameIid === iid) {
    try { if (await refreshInPlace(doc, openIds, toBottom)) { $("bulk").hidden = true; return; } } catch (e) { /* fall back to loading it */ }
  }
  frameIid = "";
  frame.onload = () => {
    const d = frameDoc(); if (!d) return;
    frameIid = p.site ? "" : iid;
    hookFrame(); markPictures(d);
    for (const id of openIds) { const el = d.getElementById(id); if (el) el.open = true; }
    settleScroll(d, composerOn && !keepScroll ? "bottom" : y);
    enhanceFiles();
    startWatch();   // (the player: the bar and the sync hooks; elsewhere it just hides the bar)
  };
  $("bulk").hidden = true;
  if (!keepScroll) {
    applyPhone();
    if (iid !== "global_index") fileDetail = "";
    if (look.details_panel === "always") detailsOn = true;   // "always open": every chat opens with its details
    updateList(); updateDetails();
  }
  // a ZeroNode website comes from /site (fetched over ZeroNode); every other page from /view
  frame.src = p.site ? p.site : "/view?iid=" + encodeURIComponent(iid) + "&t=" + Date.now();
}

const lastChannel = {};   // "group:<id>" → its channel you opened last (ZeroNode remembers it too, for next time)
async function go(next, remember = true) {
  const chan = /^(group:[0-9a-f]{64}):chat(:[^:]+)?$/.exec(next);
  if (chan) lastChannel[chan[1]] = next;
  if (remember && next !== iid) { back.push(iid); fwd = []; }
  iid = next; history.replaceState(null, "", "#" + encodeURIComponent(iid));
  try { if (iid !== "legal") localStorage.setItem("zn-last", iid); } catch (e) { /* private mode */ }
  document.body.classList.remove("menu-open");
  await loadPage(false);
}

function hookFrame() {
  const d = frameDoc();
  if (!d || d.__znHooked) return;
  d.__znHooked = true;
  d.addEventListener("click", onFrameClick, true);
  d.addEventListener("keydown", onKeys);
  d.addEventListener("keydown", onPictureKey);
}
function onPictureKey(e) {
  if ((e.key === "Enter" || e.key === " ") && e.target.matches && e.target.matches("img.meme") && lbCid(e.target)) {
    e.preventDefault(); openLightbox(e.target);
  }
}

function onFrameClick(e) {
  const pic = e.target.closest ? e.target.closest("img.meme") : null;
  if (pic && lbCid(pic)) { e.preventDefault(); openLightbox(pic); return; }
  const a = e.target.closest ? e.target.closest("a") : null;
  if (!a) return;
  const href = a.getAttribute("href") || "";
  if (href.startsWith("#") && !href.startsWith("#zn-")) return;   // a jump inside the page: the page scrolls by itself
  e.preventDefault();
  if (href === "#zn-details") { setDetails(!detailsOn); return; }
  if (href.startsWith("#zn-file:")) { fileDetail = href.slice(9); updateDetails(); return; }
  if (href.startsWith("#zn-filter:")) { fileFilter = href.slice(11); applyFileFilter(); return; }
  if (href && href !== "#") act("/api/click", {url: href});
}

// -- the second column (Chats / Settings) and the Details panel --------------------------------------------------
let chatItems = [], chatFilter = "all", chatQuery = "", listShown = "", detailsOn = false, fileDetail = "", fileFilter = "all";
try { detailsOn = localStorage.getItem("zn-details") === "1"; } catch (e) { /* private mode */ }

// -- on a phone: the list (Chats, a group's channels, Settings) full screen first, then the page with ← back -----
let phoneList = false, listClick = false;
function isPhone() { return window.matchMedia("(max-width: 760px)").matches; }
function listRoot(id) {
  if (id === "chats" || id.startsWith("friend:")) return "chats";
  if (id === "settings" || id.startsWith("settings_")) return "settings";
  const m = /^group:([0-9a-f]{64})/.exec(id);
  return m ? "group:" + m[1] : "";
}
function applyPhone() {
  const root = listRoot(iid);
  phoneList = isPhone() && !!root && root === iid && !listClick;   // tapped "Chats" / a group / Settings: its list
  listClick = false;
  document.body.classList.toggle("phone-list", phoneList);
  $("up").hidden = !(isPhone() && root && !phoneList);
}

function listKind() {
  if (iid === "chats" || iid.startsWith("friend:")) return "chats";
  if (/^group:[0-9a-f]{64}(:|$)/.test(iid)) return "group:" + iid.split(":")[1];
  if (iid === "settings" || iid.startsWith("settings_")) return "settings";
  return "";
}

function when(ts) {
  if (!ts) return "";
  const d = new Date(ts * 1000), now = new Date();
  if (d.toDateString() === now.toDateString()) return d.toLocaleTimeString([], {hour: "2-digit", minute: "2-digit"});
  if (now - d < 6 * 86400000) return d.toLocaleDateString([], {weekday: "short"});
  return d.toLocaleDateString([], {day: "numeric", month: "short"});
}

async function updateList() {
  const kind = listKind();
  document.body.classList.toggle("listmode", !!kind);
  const list = $("list");
  list.hidden = !kind;
  if (!kind) { listShown = ""; return; }
  if (kind !== listShown) {
    listShown = kind;
    if (kind.startsWith("group:")) drawGroupColumn(kind.slice(6));
    else if (kind === "chats") {
      list.innerHTML = '<div class="list-head"><h2>Chats</h2><button type="button" id="newchat" class="primary" title="Add a friend">＋ Friend</button></div>'
        + '<div class="list-search"><input id="chatfind" placeholder="Find a chat" aria-label="Find a chat" autocomplete="off"></div>'
        + '<div class="list-chips" role="group" aria-label="Show">'
        + [["all", "All"], ["online", "Online"], ["unread", "Unread"]].map(([k, l]) =>
          `<button type="button" data-f="${k}" aria-pressed="${k === chatFilter}">${l}</button>`).join("")
        + '</div><div id="listrows" role="list"></div>';
      $("chatfind").value = chatQuery;
      $("chatfind").addEventListener("input", (e) => { chatQuery = e.target.value.toLowerCase(); drawChats(); });
      for (const b of list.querySelectorAll(".list-chips button")) b.addEventListener("click", () => {
        chatFilter = b.dataset.f;
        for (const x of list.querySelectorAll(".list-chips button")) x.setAttribute("aria-pressed", x === b ? "true" : "false");
        drawChats();
      });
      $("newchat").addEventListener("click", () => act("/api/click", {url: "p2p://addfriend"}));
    } else {
      const settings = (navItems.find((n) => n.iid === "settings") || {children: []});
      list.innerHTML = '<div class="list-head"><h2>Settings</h2><a href="#home" id="setback">← Back</a></div><div id="listrows"></div>';
      $("setback").addEventListener("click", (e) => { e.preventDefault(); go("home"); });
      const rows = $("listrows");
      for (const node of [{iid: "settings", label: "Overview"}].concat(settings.children || [])) {
        const a = document.createElement("a"); a.className = "setlink"; a.href = "#" + node.iid; a.dataset.iid = node.iid;
        a.innerHTML = icon(node.iid === "settings" ? "settings" : node.iid, 18) + "<span></span>";
        a.querySelector("span").textContent = node.label;
        a.addEventListener("click", (e) => { e.preventDefault(); go(node.iid); });
        rows.append(a);
      }
    }
  }
  if (kind === "chats") await fetchChats();
  markList();
}

async function fetchChats() {
  try { chatItems = (await api("/api/conversations")).items || []; } catch (e) { return; }
  drawChats();
}

function drawChats() {
  const rows = $("listrows"); if (!rows || listShown !== "chats") return;
  rows.innerHTML = "";
  const shown = chatItems.filter((c) => (chatFilter === "all" || (chatFilter === "online" && c.online) || (chatFilter === "unread" && c.unread))
    && (!chatQuery || c.name.toLowerCase().includes(chatQuery) || c.preview.toLowerCase().includes(chatQuery)));
  if (!shown.length) {
    rows.innerHTML = '<p class="muted small" style="padding:0 16px">' + (chatItems.length ? "Nothing here." :
      "No private chats yet — add a friend with their contact link. Group chats are in each group on the left.") + "</p>";
    return;
  }
  for (const c of shown) {
    const a = document.createElement("a");
    a.className = "conv" + (c.unread ? " unread" : ""); a.href = "#" + c.iid; a.dataset.iid = c.iid; a.setAttribute("role", "listitem");
    a.innerHTML = '<span class="avatar' + (c.kind === "group" ? " sq" : "") + '" aria-hidden="true"><b></b>'
      + (c.kind === "friend" ? '<i class="presence ' + (c.online ? "on" : "off") + '"></i>' : "") + "</span>"
      + '<span class="conv-main"><span class="conv-top"><b></b><time></time></span><span class="conv-prev"></span></span>'
      + (c.unread ? '<span class="count"></span>' : "");
    a.querySelector(".avatar b").textContent = c.kind === "group" ? (c.letter || "#") : c.letter;
    a.querySelector(".conv-top b").textContent = (c.muted ? "🔕 " : "") + c.name;
    a.querySelector("time").textContent = when(c.ts);
    a.querySelector(".conv-prev").textContent = c.preview;
    if (c.unread) a.querySelector(".count").textContent = c.unread;
    a.setAttribute("aria-label", c.name + (c.kind === "friend" ? (c.online ? ", online" : ", offline") : ", group")
      + (c.unread ? ", " + c.unread + " unread" : ""));
    a.addEventListener("click", (e) => { e.preventDefault(); go(c.iid); });
    rows.append(a);
  }
  markList();
}

// a group's own column: its channels, like the design (Talk · Plan · Files · Admins only)
function drawGroupColumn(gid) {
  const list = $("list");
  const groups = (navItems.find((n) => n.iid === "groups_root") || {children: []}).children || [];
  const g = groups.find((n) => n.iid === "group:" + gid);
  if (!g) { list.innerHTML = '<div class="list-head"><h2>Group</h2></div>'; return; }
  list.innerHTML = '<div class="list-head"><span class="avatar sq" aria-hidden="true"><b></b></span><h2></h2></div>'
    + '<nav id="listrows" aria-label="Channels"></nav>';
  list.querySelector(".list-head b").textContent = g.avatar || "#";
  list.querySelector(".list-head h2").textContent = g.label;
  const parts = Object.fromEntries((g.children || []).map((c) => [c.iid.split(":")[2], c]));
  const rows = $("listrows");
  const sections = [
    ["", [["", "ⓘ", "About this group", "group:" + gid]]],
    ["Talk", [["chat", "#", "general"]].concat((g.channels || []).map((c) => ["", c.who === "admins" ? "📢" : "#", c.label, c.iid]))],
    ["Plan", [["notes", "", "Notes"], ["tasks", "", "Tasks"], ["forum", "", "Forum"]]],
    ["Files", [["files", "", "Shared files"]]],
    ["Admins only", [["admin", "", "Admin panel"]]],
  ];
  for (const [title, items] of sections) {
    const present = items.filter(([part, , , direct]) => direct || parts[part]);
    if (!present.length) continue;
    if (title) {
      const h = document.createElement("div"); h.className = "chan-sec"; h.textContent = title; rows.append(h);
      if (title === "Talk" && g.staff) {   // owner and admins make channels
        const plus = document.createElement("button"); plus.type = "button"; plus.className = "chan-add icon-btn";
        plus.innerHTML = icon("plus", 16); plus.setAttribute("aria-label", "New channel"); plus.title = "New channel";
        plus.addEventListener("click", () => act("/api/click", {url: "p2p://group/" + gid + "/channel/new"}));
        h.append(plus);
      }
    }
    for (const [part, mark, label, direct] of present) {
      const target = direct || parts[part].iid;
      const a = document.createElement("a"); a.className = "chan"; a.href = "#" + target; a.dataset.iid = target;
      if (part === "chat" || target.includes(":chat:")) a.dataset.exact = "1";   // a channel isn't "inside" #general
      a.innerHTML = (mark ? '<span class="hash" aria-hidden="true"></span>' : icon({files: "global_index", "": "help"}[part] || part, 18)) + "<span></span>";
      if (mark) a.querySelector(".hash").textContent = mark;
      a.querySelector("span:last-child").textContent = label;
      a.addEventListener("click", (e) => { e.preventDefault(); go(target); });
      rows.append(a);
    }
  }
}

async function newGroup() {
  const pick = await askForm({kind: "choice", title: "Groups", options: [
    {value: "p2p://group/create", label: "🔒 New group", hint: "private, only people you invite"},
    {value: "p2p://group/joinprompt", label: "🔑 Join a group", hint: "with an invite link"}]});
  if (pick) act("/api/click", {url: pick});
}

function markList() {
  for (const a of document.querySelectorAll("#list a[data-iid]")) {
    const t = a.dataset.iid;
    // a channel stays marked on its sub-pages too (a forum topic, a note)
    const on = t === iid || (a.classList.contains("chan") && !a.dataset.exact && t.split(":").length === 3 && iid.startsWith(t + ":"));
    a.classList.toggle("on", on);
    if (on) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
  }
}

function detailsTarget() {
  if (iid.startsWith("friend:") && !iid.includes(":find:")) return "chatinfo:" + iid.split(":").slice(0, 2).join(":");
  const m = /^group:([0-9a-f]{64}):chat(:[0-9a-f]{64})?$/.exec(iid);
  if (m) return "chatinfo:group:" + m[1];
  if (iid === "global_index" && fileDetail) return "fileinfo:" + fileDetail;
  return "";
}

function setDetails(on) {
  detailsOn = on;
  try { localStorage.setItem("zn-details", on ? "1" : "0"); } catch (e) { /* private mode */ }
  if (!on) fileDetail = "";
  updateDetails();
}

function updateDetails() {
  const target = detailsTarget();
  const chat = target.startsWith("chatinfo:");
  const mode = look.details_panel || "remember";
  const show = !!target && (chat ? detailsOn && mode !== "never" : true);
  $("details").hidden = !show;
  $("details-btn").hidden = !chat || mode === "never";
  $("details-btn").setAttribute("aria-expanded", show ? "true" : "false");
  if (show) {
    const dv = $("dview");
    dv.onload = () => {
      const d = dv.contentDocument; if (!d) return;
      d.addEventListener("click", onFrameClick, true);
      d.addEventListener("keydown", onPictureKey); markPictures(d);
      $("details-title").textContent = (d.title || "Details").replace(/^ⓘ\s*/, "");
    };
    dv.src = "/view?iid=" + encodeURIComponent(target) + "&t=" + Date.now();
  }
}

// Files: filter chips, the filter box, ticking rows (bulk actions)
function fileRows() { const d = frameDoc(); return d ? Array.from(d.querySelectorAll("tr[data-cid]")) : []; }
function applyFileFilter() {
  const d = frameDoc(); if (!d) return;
  const q = (d.getElementById("filefind") || {value: ""}).value.toLowerCase();
  for (const tr of fileRows()) {
    const okKind = fileFilter === "all" || tr.dataset.scope === fileFilter || tr.dataset.kind === fileFilter;
    tr.classList.toggle("filtered", !(okKind && (!q || tr.dataset.name.includes(q) || tr.textContent.toLowerCase().includes(q))));
  }
  for (const chip of d.querySelectorAll("a.chip")) chip.classList.toggle("on", chip.getAttribute("href") === "#zn-filter:" + fileFilter);
}
function picked() { return fileRows().filter((tr) => { const b = tr.querySelector("input.pick"); return b && b.checked; }); }
function updateBulk() {
  const rows = picked(); const bar = $("bulk");
  for (const tr of fileRows()) tr.classList.toggle("picked", rows.includes(tr));
  bar.hidden = !rows.length;
  if (!rows.length) return;
  bar.innerHTML = '<b></b><button type="button" data-b="copy">📋 Copy links</button>'
    + '<button type="button" data-b="stop" class="danger">⏹ Stop sharing</button><button type="button" data-b="clear" class="end">Clear</button>';
  bar.querySelector("b").textContent = rows.length + " selected";
  bar.querySelector('[data-b="copy"]').onclick = () => showCopy(rows.map((tr) => tr.dataset.cid).join("\n"));
  bar.querySelector('[data-b="clear"]').onclick = () => { for (const tr of rows) tr.querySelector("input.pick").checked = false; updateBulk(); };
  bar.querySelector('[data-b="stop"]').onclick = async () => {
    const sure = await askForm({kind: "confirm", title: "Stop sharing", prompt: "Stop sharing " + rows.length + " file(s)? People can't get them from you anymore."});
    if (!sure) return;
    for (const tr of rows) {
      const url = tr.dataset.gid ? "p2p://group/" + tr.dataset.gid + "/unshare/" + tr.dataset.cid : "p2p://unshare/" + tr.dataset.cid;
      try { await api("/api/click", {iid, url, answers: [true, true]}); } catch (e) { /* next one */ }
    }
    toast("ok", "Stopped sharing " + rows.length + " file(s).");
    $("bulk").hidden = true; await loadPage(true);
  };
}
function enhanceFiles() {
  const d = frameDoc(); if (!d || iid !== "global_index") return;
  const box = d.getElementById("filefind");
  if (box) box.addEventListener("input", applyFileFilter);
  for (const b of d.querySelectorAll("input.pick")) b.addEventListener("change", updateBulk);
  applyFileFilter(); updateBulk();
}

async function act(path, body, answers = []) {
  if (busy) return; busy = true;
  let r;
  try { r = await api(path, Object.assign({iid, answers}, body)); } finally { busy = false; }
  for (const l of r.logs || []) toast(l[0], l[1]);
  if (r.copied) showCopy(r.copied);
  for (const url of r.downloads || []) download(url);
  if (r.need) {
    const answer = await ask(r.need);
    return act(path, body, answers.concat([answer]));
  }
  if (r.error) toast("err", r.error);
  if (String(body.url || "").startsWith("p2p://watch/") && !(r.nav && r.nav !== iid)) { watchTick(); return; }  // keep playing
  if (r.nav && r.nav !== iid) await go(r.nav); else {
    if (String(body.url || "").startsWith("p2p://set/") || String(body.url || "").startsWith("p2p://look/")) await pollState();
    await loadPage(true);
    if (!$("details").hidden) updateDetails();
    if (listShown === "chats") fetchChats();
  }
}

function download(url) { const a = document.createElement("a"); a.href = url; a.download = ""; document.body.append(a); a.click(); a.remove(); }

async function showCopy(text) {
  try { await navigator.clipboard.writeText(text); toast("ok", "Copied: " + text.slice(0, 80)); return; } catch (e) { /* fall through */ }
  await ask({kind: "copy", title: "Copy this", prompt: "Select it and copy (Ctrl+C):", initial: text});
}

// -- files: the system's own file dialog in the app window, an upload in a browser ---------------------------------
function nativePick(kind, initial) {
  if (!local) return null;
  if (canPick) {   // ZeroNode opens the system's dialog for its own window (asked over the local connection)
    return api("/api/pick", {kind, initial: initial || ""}).then((r) => r.unsupported ? null : (r.paths || []));
  }
  if (window.webkit && window.webkit.messageHandlers && window.webkit.messageHandlers.znpick) {
    return new Promise((resolve) => {
      window.__znPickDone = (paths) => resolve(paths || []);
      window.webkit.messageHandlers.znpick.postMessage(JSON.stringify({kind, initial: initial || ""}));
    });
  }
  return null;
}

async function uploadFile(file) {
  toast("", "Uploading " + file.name + " …");
  const r = await fetch("/api/upload?name=" + encodeURIComponent(file.name),
    {method: "POST", headers: {"X-ZN-CSRF": csrf, "Content-Type": "application/octet-stream"}, body: file});
  if (!r.ok) { toast("err", "Upload failed."); return ""; }
  return (await r.json()).token;
}

function pickUploads(multiple) {
  return new Promise((resolve) => {
    const input = $("filepick"); input.value = ""; input.multiple = !!multiple;
    input.onchange = async () => {
      const tokens = [];
      for (const f of input.files) { const t = await uploadFile(f); if (t) tokens.push(t); }
      resolve(tokens);
    };
    input.click();
    window.addEventListener("focus", () => setTimeout(() => { if (!input.files.length) resolve([]); }, 800), {once: true});
  });
}

async function pickFiles(kind, initial) {
  const native = nativePick(kind, initial);
  if (native) {
    const paths = await native;
    if (kind === "files") return {paths};
    return paths.length ? {path: paths[0]} : "";
  }
  if (kind === "folder" || kind === "save") return null;   // (a browser can't: asked as text below)
  const tokens = await pickUploads(kind === "files");
  return kind === "files" ? tokens : (tokens[0] || "");
}

function ask(need) {
  // A question the app would ask in a small window: the answer goes back and the same click runs again with it.
  if (need.kind === "file" || need.kind === "files" || ((need.kind === "folder" || need.kind === "save") && local)) {
    return pickFiles(need.kind, need.initial).then((v) => v === null ? askForm(need) : v);
  }
  return askForm(need);
}

function askForm(need) {
  return new Promise((resolve) => {
    const before = document.activeElement;
    $("mtitle").textContent = need.title || "ZeroNode"; $("mtext").textContent = need.prompt || "";
    const fields = $("mfields"); fields.innerHTML = "";
    let get = () => null, cancelValue = null;
    $("mok").hidden = false;
    if (need.kind === "choice") {
      // pick one: every option is a button; choosing it answers at once
      $("mok").hidden = true; $("mcancel").textContent = "Cancel";
      const box = document.createElement("div"); box.className = need.grid ? "choice-grid" : "";
      for (const opt of need.options || []) {
        const b = document.createElement("button"); b.type = "button"; b.className = "choice" + (opt.danger ? " danger" : "");
        if (opt.image) {
          const img = document.createElement("img"); img.src = opt.image; img.alt = opt.label; b.append(img); b.title = opt.label;
        } else {
          b.innerHTML = "<b></b><span class=\"muted small\"></span>";
          b.querySelector("b").textContent = opt.label; b.querySelector("span").textContent = opt.hint || "";
        }
        b.addEventListener("click", () => done(opt.value));
        box.append(b);
      }
      fields.append(box);
    } else if (need.kind === "form") {
      $("mok").textContent = need.submit || "OK"; $("mcancel").textContent = "Cancel";
      const getters = {};
      for (const f of need.fields || []) {
        const wrap = document.createElement("label"); wrap.className = "field";
        if (f.label) { const t = document.createElement("span"); t.textContent = f.label; wrap.append(t); }
        let el;
        if (f.type === "select") {
          el = document.createElement("select");
          for (const [value, label] of f.options || []) { const o = document.createElement("option"); o.value = value; o.textContent = label; el.append(o); }
          el.value = f.value == null ? "" : String(f.value);
          getters[f.name] = () => el.value;
        } else if (f.type === "checks") {
          el = document.createElement("div"); el.className = "checks";
          const boxes = [];
          for (const [value, label, on] of f.options || []) {
            const row = document.createElement("label"); const box = document.createElement("input");
            box.type = "checkbox"; box.value = value; box.checked = !!on; row.append(box, document.createTextNode(" " + label));
            el.append(row); boxes.push(box);
          }
          getters[f.name] = () => boxes.filter((b) => b.checked).map((b) => b.value);
        } else if (f.type === "textarea") {
          el = document.createElement("textarea"); el.value = f.value || ""; getters[f.name] = () => el.value;
        } else {
          el = document.createElement("input");
          el.type = {password: "password", number: "number", datetime: "datetime-local"}[f.type] || "text";
          el.value = f.value == null ? "" : String(f.value); getters[f.name] = () => el.value;
        }
        wrap.append(el); fields.append(wrap);
      }
      get = () => { const out = {}; for (const k in getters) out[k] = getters[k](); return out; };
    } else if (need.kind === "info") {
      // a safe preview: text, or a picture ZeroNode made (never the file itself)
      $("mok").textContent = "Close"; $("mcancel").hidden = true;
      if (need.image) { const img = document.createElement("img"); img.src = need.image; img.alt = need.title || "preview"; img.className = "preview"; fields.append(img); }
      if (need.text) { const pre = document.createElement("pre"); pre.className = "preview"; pre.textContent = need.text; fields.append(pre); }
    } else if (need.kind === "confirm") {
      $("mok").textContent = "Yes"; $("mcancel").textContent = "No"; get = () => true; cancelValue = false;
    } else if (need.kind === "compose") {
      $("mok").textContent = "Save"; $("mcancel").textContent = "Cancel";
      let title = null;
      if (need.title_field) { title = document.createElement("input"); title.placeholder = "Title"; title.setAttribute("aria-label", "Title"); title.value = (need.initial || {}).title || ""; fields.append(title); }
      const body = document.createElement("textarea"); body.placeholder = "Text (**bold**, *italic*, - lists, ## headings)";
      body.setAttribute("aria-label", "Text"); body.value = (need.initial || {}).body || ""; fields.append(body);
      get = () => ({title: title ? title.value : "", body: body.value});
    } else {
      $("mok").textContent = "OK"; $("mcancel").textContent = need.kind === "copy" ? "Close" : "Cancel";
      const input = document.createElement("input");
      input.type = need.secret ? "password" : (need.kind === "int" ? "number" : "text");
      input.setAttribute("aria-label", need.prompt || need.title || "Answer");
      input.value = need.initial == null ? "" : String(need.initial);
      if (need.kind === "copy") { input.readOnly = true; }
      if (need.kind === "folder") input.placeholder = "/path/to/folder on the computer running ZeroNode";
      fields.append(input);
      get = () => need.kind === "int" ? (input.value === "" ? null : Number(input.value)) : input.value;
      cancelValue = need.kind === "folder" ? "" : null;
    }
    $("modal").hidden = false;
    const first = fields.querySelector("input,textarea,select,button") || ($("mok").hidden ? $("mcancel") : $("mok"));
    first.focus(); if (first.select) first.select();
    function done(value) {
      $("modal").hidden = true; $("mform").onsubmit = null; $("mcancel").onclick = null; $("mcancel").hidden = false;
      if (before && before.focus) before.focus();
      resolve(value);
    }
    $("mform").onsubmit = (e) => { e.preventDefault(); done(get()); };
    $("mcancel").onclick = () => done(cancelValue);
    $("modal").onkeydown = (e) => { if (e.key === "Escape") done(cancelValue); };
  });
}

// -- navigation: the sidebar tree (or icon rail), and tabs at the bottom on a phone ---------------------------------
const DEFAULT_OPEN = ["chats", "groups_root", "sites", "settings", "global_index", "friends"];
let opened = {};
try { opened = JSON.parse(localStorage.getItem("zn-open") || "{}"); } catch (e) { opened = {}; }
function isOpen(id) { return Object.prototype.hasOwnProperty.call(opened, id) ? opened[id] : DEFAULT_OPEN.includes(id); }
function setOpen(id, on) {
  opened[id] = on;
  try { localStorage.setItem("zn-open", JSON.stringify(opened)); } catch (e) { /* private mode */ }
}

function navLead(node, depth) {
  if (node.avatar) {
    const dot = node.dot ? '<i class="presence ' + node.dot + '"></i>' : "";
    return '<span class="avatar' + (node.square ? " sq" : "") + '" aria-hidden="true"><b></b>' + dot + "</span>";
  }
  if (node.hash) return '<span class="hash" aria-hidden="true">#</span>';
  if (node.dot && !node.icon) return '<span class="statedot ' + node.dot + '" aria-hidden="true"></span>';
  return icon(node.icon || node.iid, depth ? 16 : 20);
}

function renderNode(node, depth) {
  const li = document.createElement("li");
  if (node.section) {
    // 📌 Pinned: a heading and the chats under it (in the icon rail just their pictures)
    li.className = "section";
    let h;
    if (node.link) {
      h = document.createElement("a"); h.href = "#" + node.iid; h.dataset.iid = node.iid;
      h.addEventListener("click", (e) => { e.preventDefault(); go(node.iid); });
    } else h = document.createElement("div");
    h.className = "section-title"; h.id = "sec-" + node.iid; h.textContent = node.label; li.append(h);
    const ul = document.createElement("ul"); ul.setAttribute("aria-labelledby", h.id);
    for (const child of node.children || []) ul.append(renderNode(child, 0));
    if (node.action) {
      const item = document.createElement("li"), row = document.createElement("div"), a = document.createElement("a");
      row.className = "row depth0"; a.href = "#"; a.className = "navact"; a.title = node.action.label;
      a.innerHTML = icon(node.action.icon, 20) + '<span class="label"></span>';
      a.querySelector(".label").textContent = node.action.label;
      a.addEventListener("click", (e) => { e.preventDefault(); newGroup(); });
      const space = document.createElement("span"); space.className = "twisty-space";
      row.append(space, a); item.append(row); ul.append(item);
    }
    li.append(ul);
    return li;
  }
  const row = document.createElement("div"); row.className = "row depth" + Math.min(depth, 3);
  // Chats and Settings list their contents in their own column, so the tree doesn't repeat them
  const kids = node.column ? [] : (node.children || []);
  if (kids.length) {
    const t = document.createElement("button");
    t.type = "button"; t.className = "twisty"; t.innerHTML = icon("chevron", 14);
    const sync = () => {
      const on = isOpen(node.iid);
      t.setAttribute("aria-expanded", on ? "true" : "false");
      t.setAttribute("aria-label", (on ? "Hide" : "Show") + " what's under " + node.label);
    };
    sync();
    t.addEventListener("click", () => {
      setOpen(node.iid, !isOpen(node.iid)); sync();
      li.querySelector(":scope > ul").hidden = !isOpen(node.iid);
    });
    row.append(t);
  } else {
    const space = document.createElement("span"); space.className = "twisty-space"; row.append(space);
  }
  const a = document.createElement("a");
  a.href = "#" + encodeURIComponent(node.iid); a.dataset.iid = node.iid; a.title = node.label;
  a.innerHTML = navLead(node, depth) + '<span class="label"></span>';
  a.querySelector(".label").textContent = node.label;
  const letter = a.querySelector(".avatar b"); if (letter) letter.textContent = node.avatar;
  if (node.dot) a.setAttribute("aria-description", node.dot === "on" ? "online" : "offline");
  if (node.badge) {
    const c = document.createElement("span"); c.className = "count"; c.textContent = node.badge;
    c.setAttribute("aria-label", node.badge + " " + (node.badge_label || "new")); a.append(c);
  } else if (node.note) {
    const n = document.createElement("span"); n.className = "note"; n.textContent = node.note; a.append(n);
  }
  // a group opens the channel you were in last there (its column still has "About this group"); on a phone a
  // group shows its list of channels first
  a.addEventListener("click", (e) => {
    e.preventDefault();
    const last = lastChannel[node.iid] || node.last;
    go(last && !isPhone() ? last : node.iid);
  });
  row.append(a); li.append(row);
  if (kids.length) {
    const ul = document.createElement("ul"); ul.setAttribute("role", "group"); ul.hidden = !isOpen(node.iid);
    for (const child of kids) ul.append(renderNode(child, depth + 1));
    li.append(ul);
  }
  return li;
}

function buildNav(items) {
  navItems = items;
  if (listShown.startsWith("group:")) { drawGroupColumn(listShown.slice(6)); markList(); }
  const side = $("side"); side.innerHTML = "";
  const top = document.createElement("ul"), bottom = document.createElement("ul");
  bottom.className = "bottom";
  for (const node of items) ((node.iid === "settings" || node.iid === "help") ? bottom : top).append(renderNode(node, 0));
  side.append(top, bottom);
  const me = profiles.find((p) => p.current);
  if (me && (local || profiles.length > 1)) {   // 👤 which profile this is — and (in the app's window) switch
    const btn = document.createElement("button"); btn.type = "button"; btn.id = "profile"; btn.title = "Profile: " + me.name;
    btn.innerHTML = '<span class="avatar"><b></b></span><span class="label"><span class="muted small">Profile</span><br><b></b></span>'
      + (local ? '<span class="swap" aria-hidden="true">⇄</span>' : "");
    btn.querySelector(".avatar b").textContent = me.name.slice(0, 1).toUpperCase();
    btn.querySelector(".label b").textContent = me.name;
    btn.setAttribute("aria-label", "Profile " + me.name + (local ? " — switch profile" : ""));
    btn.disabled = !local;
    btn.addEventListener("click", switchProfile);
    side.append(btn);
  }
  if (!local) {   // a browser on another device: say where this lives
    const note = document.createElement("p"); note.className = "server-note";
    note.textContent = "You're using the web interface of " + (deviceName || "your ZeroNode") + ". It's reachable only in your "
      + "home network (or through your VPN) — never forward its port to the internet.";
    side.append(note);
  }
  const tabs = $("tabs"); tabs.innerHTML = "";
  for (const [id, label] of [["home", "Home"], ["chats", "Chats"], ["global_index", "Files"], ["more", "More"]]) {
    const a = document.createElement("a"); a.href = "#" + id; a.dataset.iid = id;
    a.innerHTML = icon(id, 22) + "<span></span>"; a.querySelector("span").textContent = label;
    a.addEventListener("click", (e) => {
      e.preventDefault();
      if (id === "more") document.body.classList.toggle("menu-open"); else go(id);
    });
    tabs.append(a);
  }
  markNav();
}

async function switchProfile() {
  const options = profiles.map((p) => ({value: p.id, label: (p.current ? "● " : "") + p.name,
                                       hint: p.current ? "in use now" : "switch to it — ZeroNode restarts"}));
  options.push({value: "__new", label: "＋ New profile…", hint: "its own identity, friends, groups and chats"});
  options.push({value: "__manage", label: "Manage profiles", hint: "delete one, back up — Settings → You & your devices"});
  const pick = await askForm({kind: "choice", title: "Profiles",
    prompt: "Each profile is a separate you: its own keys, friends, groups and chats. Nothing links them.", options});
  if (!pick) return;
  if (pick === "__manage") return go("settings_identity");
  if (pick === "__new") return act("/api/click", {url: "p2p://identity/new"});
  const target = profiles.find((p) => p.id === pick);
  if (!target || target.current) return;
  toast("", "Switching to " + target.name + " — ZeroNode closes and opens again with it …");
  act("/api/click", {url: "p2p://identity/switch/" + pick});
}

function markNav() {
  const top = iid.split(":")[0];
  // open the branches above the page that's shown, so it's visible in the tree
  const here = document.querySelector('#side a[data-iid="' + CSS.escape(iid) + '"]');
  if (here) {
    for (let ul = here.closest("ul[role=group]"); ul; ul = ul.parentElement.closest("ul[role=group]")) {
      if (ul.hidden) {
        ul.hidden = false;
        const parentLink = ul.parentElement.querySelector(":scope > .row a");
        if (parentLink) setOpen(parentLink.dataset.iid, true);
        const t = ul.parentElement.querySelector(":scope > .row .twisty");
        if (t) t.setAttribute("aria-expanded", "true");
      }
    }
  }
  for (const a of document.querySelectorAll("#side a, #tabs a")) {
    const inTabs = !!a.closest("#tabs");
    const on = a.dataset.iid === iid
      || (a.dataset.iid === "chats" && top === "friend")   // the Chats column is open
      || (a.dataset.iid === "settings" && top.startsWith("settings_"))
      || (top === "group" && a.dataset.iid === "group:" + iid.split(":")[1])   // the group whose channel is open
      || (!here && (
      (a.dataset.iid === "sites" && (top === "site" || top === "zsite"))))
      || (inTabs && a.dataset.iid === "global_index" && ["transfers", "shared_with_me"].includes(iid));
    a.classList.toggle("on", on);
    if (on) a.setAttribute("aria-current", "page"); else a.removeAttribute("aria-current");
  }
}

let navDigest = "";
async function refreshNav(digest) {
  if (!digest || digest === navDigest) return;
  navDigest = digest;
  try { const r = await api("/api/nav"); buildNav(r.nav || []); } catch (e) { navDigest = ""; }
}

function setRail(on) {
  document.body.classList.toggle("rail", on);
  $("menu").setAttribute("aria-expanded", on ? "false" : "true");
  try { localStorage.setItem("zn-rail", on ? "1" : "0"); } catch (e) { /* private mode */ }
}

// -- traffic meter and status ------------------------------------------------------------------------------------
function rate(bps) {
  if (bps >= 1048576) return (bps / 1048576).toFixed(1) + " MB/s";
  if (bps >= 1024) return Math.round(bps / 1024) + " KB/s";
  return Math.round(bps) + " B/s";
}
function size(b) {
  if (b >= 1073741824) return (b / 1073741824).toFixed(1) + " GB";
  if (b >= 1048576) return (b / 1048576).toFixed(1) + " MB";
  if (b >= 1024) return Math.round(b / 1024) + " KB";
  return b + " B";
}
function points(values, w, h, max) {
  if (!values.length) return "";
  const step = values.length > 1 ? w / (values.length - 1) : w;
  return values.map((v, i) => (i * step).toFixed(1) + "," + (h - 2 - (v / max) * (h - 4)).toFixed(1)).join(" ");
}

let look = {};
function applyLook(s) {
  const root = document.documentElement;
  look = Object.assign(look, s);
  for (const key of ["theme", "accent", "font", "density", "messages"]) {
    if (s[key] && root.dataset[key] !== s[key]) root.dataset[key] = s[key];
  }
  if (s.text_scale) root.style.fontSize = s.text_scale + "%";
  if (s.details_panel === "never" && !$("details").hidden && detailsTarget().startsWith("chatinfo:")) updateDetails();
  for (const b of document.querySelectorAll("#detail button")) {
    b.setAttribute("aria-pressed", b.dataset.detail === (s.detail || "simple") ? "true" : "false");
  }
}

function showState(s) {
  applyLook(s);
  const chatsTab = document.querySelector('#tabs a[data-iid="chats"]');
  if (chatsTab) {
    let c = chatsTab.querySelector(".count");
    if (!s.unread) { if (c) c.remove(); } else {
      if (!c) { c = document.createElement("span"); c.className = "count"; chatsTab.append(c); }
      c.textContent = s.unread; c.setAttribute("aria-label", s.unread + " unread");
    }
  }
  const hist = s.history || [];
  const last = hist.length ? hist[hist.length - 1] : [0, 0];
  $("rate-down").textContent = "↓ " + rate(last[0]); $("rate-up").textContent = "↑ " + rate(last[1]);
  $("meter").setAttribute("aria-label", "Network traffic: down " + rate(last[0]) + ", up " + rate(last[1]) + ". Open details.");
  const recent = hist.slice(-32);
  const max = Math.max(1024, ...recent.map((x) => Math.max(x[0], x[1])));
  $("spark-down").setAttribute("points", points(recent.map((x) => x[0]), 64, 22, max));
  $("spark-up").setAttribute("points", points(recent.map((x) => x[1]), 64, 22, max));
  const pill = $("status");
  const cls = s.tor ? "ok" : (s.mode === "offline" ? "err" : "warn");
  pill.className = "pill " + cls;
  $("status-text").textContent = s.tor ? "Private · " + s.peers + (s.peers === 1 ? " connection" : " connections")
    : (s.mode === "offline" ? "Offline" : "Connecting to Tor…");
  if (s.nav_digest && s.nav_digest !== navDigest && listShown === "chats") fetchChats();
  refreshNav(s.nav_digest);
  if (!$("traffic").hidden) drawTraffic(s);
}

function drawTraffic(s) {
  const hist = s.history || [];
  const last = hist.length ? hist[hist.length - 1] : [0, 0];
  $("t-down").textContent = "↓ " + rate(last[0]); $("t-up").textContent = "↑ " + rate(last[1]);
  const today = s.today || {};
  let rx = 0, tx = 0;
  for (const k in today) { rx += today[k][0]; tx += today[k][1]; }
  $("t-today").textContent = "Today ↓ " + size(rx) + " · ↑ " + size(tx);
  const max = Math.max(1024, ...hist.map((x) => Math.max(x[0], x[1])));
  const down = points(hist.map((x) => x[0]), 600, 140, max);
  $("t-line-down").setAttribute("points", down); $("t-line-up").setAttribute("points", points(hist.map((x) => x[1]), 600, 140, max));
  $("t-area").setAttribute("d", down ? "M0,140 L" + down.replace(/ /g, " L") + " L600,140 Z" : "");
  const cats = $("t-cats"); cats.innerHTML = "";
  const total = Math.max(1, rx + tx);
  const rows = Object.entries(today).sort((a, b) => (b[1][0] + b[1][1]) - (a[1][0] + a[1][1]));
  if (!rows.length) cats.innerHTML = '<p class="muted small">Nothing yet today.</p>';
  for (const [name, v] of rows) {
    const row = document.createElement("div"); row.className = "cat";
    const pct = Math.round((v[0] + v[1]) * 100 / total);
    row.innerHTML = '<span></span><span class="bar"><i></i></span><span class="muted"></span>';
    row.children[0].textContent = name.charAt(0).toUpperCase() + name.slice(1);
    row.querySelector("i").style.width = pct + "%";
    row.children[2].textContent = "↓ " + size(v[0]) + " ↑ " + size(v[1]);
    cats.append(row);
  }
}

let lastState = null;
let noticeSeq = -1;   // messages that came later (e.g. "couldn't open that file"): shown once each
async function pollState() {
  try {
    lastState = await api("/api/state" + (noticeSeq >= 0 ? "?since=" + noticeSeq : ""));
    for (const n of lastState.notices || []) toast(n[0], n[1]);
    if (typeof lastState.notice_seq === "number") noticeSeq = lastState.notice_seq;
    showState(lastState);
  } catch (e) { /* a moment offline */ }
}

async function pollPage() {
  if (busy || document.hidden || !$("modal").hidden) return;
  if (iid.startsWith("play:")) return;   // never reload the player under someone watching
  if (mediaPlaying(frameDoc())) return;  // nor a voice message or video that's playing
  try {
    const p = await api("/api/page?iid=" + encodeURIComponent(iid) + "&digest=" + encodeURIComponent(digest));
    if (!p.same) {
      const d = frameDoc();
      const sel = d && d.getSelection && String(d.getSelection());
      if (!sel) await loadPage(true);
    }
  } catch (e) { /* a moment offline */ }
}

// -- message bar -------------------------------------------------------------------------------------------------
async function sendMessage(extra) {
  const text = $("msg").value;
  if (!text.trim() && !extra) return;
  $("msg").value = "";
  const r = await api("/api/send", Object.assign({iid, text}, extra || {}));
  for (const l of r.logs || []) toast(l[0], l[1]);
  if (r.error) toast("err", r.error);
  await loadPage(true, true);
  fetchChats();
}

// 🎤 Voice messages: recorded right here as 16 kHz mono WAV (what the classic window records too, so everyone can
// play them), then uploaded and sent. A window whose page can't use the microphone uses the app's own recorder.
const VOICE_MAX = 300, VOICE_RATE = 16000;
let rec = null;
function voiceUi(on, label) {
  $("voice").classList.toggle("rec", on); $("composer").classList.toggle("recording", on);
  $("voice").textContent = on ? "⏹ " + (label || "0:00") : "🎤";
  $("voice").setAttribute("aria-label", on ? "Stop and send the voice message" : "Record a voice message");
  $("voice-cancel").hidden = !on;
}
function wavBlob(chunks, count) {
  const buf = new ArrayBuffer(44 + count * 2), dv = new DataView(buf);
  const str = (at, t) => { for (let i = 0; i < t.length; i++) dv.setUint8(at + i, t.charCodeAt(i)); };
  str(0, "RIFF"); dv.setUint32(4, 36 + count * 2, true); str(8, "WAVE"); str(12, "fmt ");
  dv.setUint32(16, 16, true); dv.setUint16(20, 1, true); dv.setUint16(22, 1, true); dv.setUint32(24, VOICE_RATE, true);
  dv.setUint32(28, VOICE_RATE * 2, true); dv.setUint16(32, 2, true); dv.setUint16(34, 16, true);
  str(36, "data"); dv.setUint32(40, count * 2, true);
  const out = new Int16Array(buf, 44); let at = 0;
  for (const c of chunks) { out.set(c.subarray(0, Math.min(c.length, count - at)), at); at += c.length; if (at >= count) break; }
  return new Blob([buf], {type: "audio/wav"});
}
function voiceName() {
  const d = new Date(), two = (n) => String(n).padStart(2, "0");
  return `voice-${d.getFullYear()}${two(d.getMonth() + 1)}${two(d.getDate())}-${two(d.getHours())}${two(d.getMinutes())}${two(d.getSeconds())}.wav`;
}
async function voiceStart() {
  const target = iid;
  if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia || !window.isSecureContext) return voiceNative(target);
  let stream;
  try { stream = await navigator.mediaDevices.getUserMedia({audio: {channelCount: 1, echoCancellation: true, noiseSuppression: true}}); }
  catch (e) {
    if (local) return voiceNative(target);
    toast("err", e && e.name === "NotAllowedError" ? "🎤 The microphone is blocked — allow it for this page in the browser's settings."
      : "🎤 No microphone found.");
    return;
  }
  const Ctx = window.AudioContext || window.webkitAudioContext;
  const ctx = new Ctx(), source = ctx.createMediaStreamSource(stream), proc = ctx.createScriptProcessor(4096, 1, 1);
  const step = ctx.sampleRate / VOICE_RATE;
  rec = {iid: target, stream, ctx, proc, chunks: [], count: 0, acc: 0, n: 0, phase: 0, started: Date.now(), timer: null};
  proc.onaudioprocess = (ev) => {   // average down to 16 kHz as it comes in (a few MB for five minutes)
    if (!rec || rec.ctx !== ctx) return;
    const input = ev.inputBuffer.getChannelData(0), out = new Int16Array(Math.ceil(input.length / step) + 1);
    let k = 0;
    for (let i = 0; i < input.length; i++) {
      rec.acc += input[i]; rec.n++; rec.phase += 1;
      if (rec.phase >= step) { out[k++] = Math.max(-1, Math.min(1, rec.acc / rec.n)) * 0x7fff; rec.acc = 0; rec.n = 0; rec.phase -= step; }
    }
    rec.chunks.push(out.subarray(0, k)); rec.count += k;
  };
  source.connect(proc); proc.connect(ctx.destination);   // (the output stays silent: nothing echoes)
  if (ctx.state === "suspended") await ctx.resume();
  voiceUi(true);
  rec.timer = setInterval(() => {
    const secs = Math.floor((Date.now() - rec.started) / 1000);
    voiceUi(true, Math.floor(secs / 60) + ":" + String(secs % 60).padStart(2, "0"));
    if (secs >= VOICE_MAX) voiceStop(true);
  }, 250);
}
async function voiceNative(target) {
  if (!local) { toast("err", "🎤 Recording needs the https:// address of the web interface (browsers allow the microphone only on secure pages)."); return; }
  const r = await api("/api/click", {iid: target, url: "p2p://voice/start/" + encodeURIComponent(target)});
  for (const l of r.logs || []) if (l[0] === "err") { toast("err", l[1]); return; }
  rec = {iid: target, native: true, started: Date.now(), timer: null};
  voiceUi(true);
  rec.timer = setInterval(() => {
    const secs = Math.floor((Date.now() - rec.started) / 1000);
    voiceUi(true, Math.floor(secs / 60) + ":" + String(secs % 60).padStart(2, "0"));
    if (secs >= VOICE_MAX) voiceStop(true);
  }, 250);
}
async function voiceStop(send) {
  const r = rec; if (!r) return;
  rec = null; clearInterval(r.timer); voiceUi(false);
  if (r.native) {
    const res = await api("/api/click", {iid: r.iid, url: "p2p://voice/" + (send ? "stop/" : "cancel/") + encodeURIComponent(r.iid)});
    for (const l of res.logs || []) if (l[0] === "err") toast("err", l[1]);
    if (send && r.iid === iid) { await loadPage(true, true); fetchChats(); }
    return;
  }
  r.proc.disconnect(); r.stream.getTracks().forEach((t) => t.stop()); r.ctx.close().catch(() => {});
  if (!send) { toast("", "🎤 Recording thrown away."); return; }
  if (r.count < VOICE_RATE / 2) { toast("err", "🎤 Too short — click 🎤, talk, then click ⏹."); return; }
  const blob = wavBlob(r.chunks, Math.min(r.count, VOICE_MAX * VOICE_RATE));
  const token = await uploadFile(new File([blob], voiceName(), {type: "audio/wav"}));
  if (!token) return;
  const res = await api("/api/send", {iid: r.iid, text: "🎤 Voice message", upload: token});
  for (const l of res.logs || []) toast(l[0], l[1]);
  if (res.error) toast("err", res.error);
  if (r.iid === iid) await loadPage(true, true);
  fetchChats();
}
$("voice").addEventListener("click", () => { if (rec) voiceStop(true); else voiceStart(); });
$("voice-cancel").addEventListener("click", () => voiceStop(false));

// 🎞 GIFs from KLIPY: ZeroNode searches through Tor (this window never talks to KLIPY) and hands back the previews;
// the one you pick is downloaded through Tor and sent like any picture
let gifTimer = null, gifPage = 1, gifQuery = "", gifSeq = 0, gifTarget = "";
function gifNote(text, append) {
  const grid = $("gifgrid"); if (!append) grid.innerHTML = "";
  const p = document.createElement("p"); p.className = "muted"; p.textContent = text; grid.append(p);
}
function gifHead(text) { const h = document.createElement("p"); h.className = "gif-head"; h.textContent = text; $("gifgrid").append(h); }
function gifTile(it, pick) {
  const b = document.createElement("button"); b.type = "button"; b.className = "gifitem";
  b.title = it.title || "GIF"; b.setAttribute("aria-label", "Send " + (it.title || "this GIF"));
  const img = document.createElement("img"); img.src = it.img; img.alt = ""; b.append(img);
  b.addEventListener("click", () => gifSend(pick)); $("gifgrid").append(b);
}
async function gifLoad(more) {
  const seq = ++gifSeq;
  if (!more) { gifPage = 1; gifNote(gifQuery ? "Searching …" : "Loading GIFs …"); }
  let r;
  try { r = await api("/api/klipy?q=" + encodeURIComponent(gifQuery) + "&page=" + gifPage); }
  catch (e) { if (seq === gifSeq) gifNote("ZeroNode didn't answer."); return; }
  if (seq !== gifSeq) return;
  if (!more) $("gifgrid").innerHTML = "";
  const local = r.local || [], items = r.items || [];
  const favs = local.filter((g) => g.fav), mine = local.filter((g) => !g.fav);
  if (favs.length) { gifHead("⭐ Favourites"); for (const it of favs) gifTile(it, {cid: it.cid}); }
  if (mine.length) { gifHead("Your GIFs"); for (const it of mine) gifTile(it, {cid: it.cid}); }
  if (items.length) { if (!more) gifHead(gifQuery ? "KLIPY" : "Trending on KLIPY"); for (const it of items) gifTile(it, {slug: it.slug}); }
  if (r.error && !more) gifNote(r.error, true);
  if (!more && !local.length && !items.length && !r.error)
    gifNote(r.nokey ? (gifQuery ? "No GIFs from your chats match." : "GIFs you send or receive show up here.") : "No GIFs found.", true);
  if (!more && r.nokey) {   // KLIPY is optional: a quiet pointer, never a requirement
    const p = document.createElement("p"); p.className = "muted small gif-hint";
    p.append("More GIFs? KLIPY search is optional — ");
    const a = document.createElement("a"); a.href = "#settings_gifs"; a.textContent = "turn it on in Settings → GIFs";
    a.addEventListener("click", (e) => { e.preventDefault(); gifShow(false); go("settings_gifs"); });
    p.append(a, "."); $("gifgrid").append(p);
  }
  $("gifmore").hidden = !r.has_next;
  $("gifs").querySelector(".gif-foot .muted").hidden = !!r.nokey;   // (the KLIPY credit only when KLIPY is used)
  $("gifq").placeholder = r.nokey ? "Search your GIFs" : "Search KLIPY";
}
function gifShow(on) {
  if (on && !$("stickerpanel").hidden) stkShow(false);
  $("gifs").hidden = !on; $("gif").setAttribute("aria-expanded", on ? "true" : "false");
  if (on) { gifTarget = iid; $("gifq").value = ""; gifQuery = ""; $("gifq").focus(); gifLoad(false); }
}
async function gifSend(pick) {
  const target = gifTarget; gifShow(false); if (pick.slug) toast("", "🎞 Getting the GIF through Tor …");
  const r = await api("/api/klipy/send", Object.assign({iid: target}, pick));
  for (const l of r.logs || []) toast(l[0], l[1]);
  if (r.error) toast("err", r.error);
  if (target === iid) await loadPage(true, true);
  fetchChats();
}
$("gif").addEventListener("click", () => gifShow($("gifs").hidden));
$("gifs-close").addEventListener("click", () => { gifShow(false); $("gif").focus(); });
$("gifq").addEventListener("input", () => {
  clearTimeout(gifTimer); gifTimer = setTimeout(() => { gifQuery = $("gifq").value.trim(); gifLoad(false); }, 700);
});
$("gifq").addEventListener("keydown", (e) => { if (e.key === "Enter") { clearTimeout(gifTimer); gifQuery = $("gifq").value.trim(); gifLoad(false); } });
$("gifmore").addEventListener("click", () => { gifPage++; gifLoad(true); });
$("gifmanage").addEventListener("click", () => { gifShow(false); go("settings_gifs"); });

// 👥 Watch together: the bar above the player, and play / pause / jumps kept in step with the others
let watchTimer = null, watchSeq = -1, watchApplying = false, watchHere = 0, watchCid = "";
function playerEl() { const d = frameDoc(); return d ? d.querySelector("video.player, audio.player") : null; }
function stopWatch() { if (watchTimer) clearInterval(watchTimer); watchTimer = null; watchCid = ""; $("watchbar").hidden = true; }
function startWatch() {
  stopWatch();
  if (!iid.startsWith("play:")) return;
  watchCid = iid.slice(5); watchSeq = -1;
  const el = playerEl();
  if (el) {
    const tell = () => { if (!watchApplying && $("watchbar").classList.contains("on"))
      api("/api/watch", {cid: watchCid, state: el.paused ? "pause" : "play", pos: el.currentTime || 0}).catch(() => {}); };
    el.addEventListener("play", tell); el.addEventListener("pause", tell); el.addEventListener("seeked", tell);
  }
  watchTick(); watchTimer = setInterval(watchTick, 1000);
}
async function watchTick() {
  if (!watchCid || document.hidden) return;
  let w; try { w = await api("/api/watch?cid=" + watchCid); } catch (e) { return; }
  const bar = $("watchbar"), el = playerEl();
  bar.hidden = false; bar.innerHTML = "";
  const text = document.createElement("span"); text.className = "grow"; bar.append(text);
  const button = (label, url, primary) => { const b = document.createElement("button"); b.type = "button"; b.textContent = label;
    if (primary) b.className = "primary"; b.addEventListener("click", () => act("/api/click", {url})); bar.append(b); };
  bar.classList.toggle("on", !!w.joined);
  if (w.joined) {
    const people = (w.people || []).concat(["you"]);
    text.textContent = "👥 Watching together in " + w.chat_name + " · " + people.join(", ") + " — play, pause and jumps are shared.";
    button("Watch on my own", "p2p://watch/leave/" + watchCid);
    if (el && w.seq !== watchSeq) {
      watchSeq = w.seq;
      if (!w.by_me) {   // someone else played / paused / jumped
        watchApplying = true;
        if (Math.abs((el.currentTime || 0) - w.pos) > 1.5) el.currentTime = w.pos;
        if (w.state === "play" && el.paused) el.play().catch(() => {});
        if (w.state === "pause" && !el.paused) el.pause();
        setTimeout(() => { watchApplying = false; }, 400);
      }
    }
    if (el && Date.now() - watchHere > 10000) {   // "still watching" for the others' bars
      watchHere = Date.now();
      api("/api/watch", {cid: watchCid, state: el.paused ? "pause" : "play", pos: el.currentTime || 0, here: true}).catch(() => {});
    }
  } else {
    const others = w.others || [];
    text.textContent = others.length ? "👥 " + others.map((o) => o.people.join(", ") + " in " + o.chat_name).join(" · ") + " — watching this now."
      : "👥 Watch this together with a group or a friend — play, pause and jumps are shared.";
    for (const o of others) { const [k, id] = o.chat.split(":"); button("Join " + o.chat_name, "p2p://watch/join/" + watchCid + "/" + k + "/" + id, true); }
    button("Watch together…", "p2p://watch/start/" + watchCid, !others.length);
  }
}

// ⏱ Send later: quick times or a date you pick; this ZeroNode sends it then (a home server even when the PC is off)
function localStamp(d) {
  const p = (n) => String(n).padStart(2, "0");
  return d.getFullYear() + "-" + p(d.getMonth() + 1) + "-" + p(d.getDate()) + "T" + p(d.getHours()) + ":" + p(d.getMinutes());
}
async function sendLater() {
  const text = $("msg").value;
  if (!text.trim()) { toast("err", "Type the message first, then ⏱ to send it later."); $("msg").focus(); return; }
  const now = new Date(), opts = [];
  const add = (d, label) => opts.push({value: String(Math.floor(d.getTime() / 1000)), label,
    hint: d.toLocaleString([], {weekday: "short", hour: "2-digit", minute: "2-digit"})});
  add(new Date(now.getTime() + 3600e3), "In 1 hour");
  add(new Date(now.getTime() + 3 * 3600e3), "In 3 hours");
  const tonight = new Date(now); tonight.setHours(20, 0, 0, 0);
  if (tonight - now > 1800e3) add(tonight, "Tonight at 20:00");
  const tomorrow = new Date(now); tomorrow.setDate(now.getDate() + 1); tomorrow.setHours(8, 0, 0, 0);
  add(tomorrow, "Tomorrow at 08:00");
  const monday = new Date(now); monday.setDate(now.getDate() + (((8 - now.getDay()) % 7) || 7)); monday.setHours(9, 0, 0, 0);
  add(monday, "Monday at 09:00");
  opts.push({value: "pick", label: "Pick a date and time…"});
  let pick = await askForm({kind: "choice", title: "⏱ Send later", options: opts,
    prompt: "This ZeroNode sends it at that time — if it isn't running then, as soon as it runs again."});
  if (!pick) return;
  if (pick === "pick") {
    const later = new Date(now); later.setDate(now.getDate() + 1); later.setHours(9, 0, 0, 0);
    const f = await askForm({kind: "form", title: "⏱ Send later", submit: "Schedule",
      fields: [{name: "when", label: "Date and time", type: "datetime", value: localStamp(later)}]});
    if (!f || !f.when) return;
    pick = String(Math.floor(new Date(f.when).getTime() / 1000));
  }
  $("msg").value = "";
  const r = await api("/api/send", {iid, text, at: Number(pick)});
  for (const l of r.logs || []) toast(l[0], l[1]);
  if (r.error) { toast("err", r.error); $("msg").value = text; }
  await loadPage(true, true);
}

function onKeys(e) {
  if (!$("lightbox").hidden) { lbKeys(e); return; }
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") { e.preventDefault(); $("address").focus(); $("address").select(); }
  else if (e.altKey && e.key === "ArrowLeft") { e.preventDefault(); $("back").click(); }
  else if (e.altKey && e.key === "ArrowRight") { e.preventDefault(); $("fwd").click(); }
  else if (e.key === "F5") { e.preventDefault(); loadPage(true); }
  else if (e.key === "Escape" && !$("traffic").hidden) { $("traffic").hidden = true; $("meter").focus(); }
  else if (e.key === "Escape" && !$("details").hidden) { setDetails(false); }
  else if (e.key === "Escape" && rec) { voiceStop(false); }
  else if (e.key === "Escape" && !$("gifs").hidden) { gifShow(false); $("gif").focus(); }
  else if (e.key === "Escape" && !$("stickerpanel").hidden) { stkShow(false); $("stickers").focus(); }
}

$("composer").addEventListener("submit", (e) => { e.preventDefault(); sendMessage(null); });
$("msg").addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendMessage(null); } });
$("attach").addEventListener("click", async () => {
  const v = await pickFiles("file");
  if (v && v.path) sendMessage({path: v.path}); else if (typeof v === "string" && v) sendMessage({upload: v});
});
const EMOJI = "😀 😃 😄 😁 😆 😅 😂 🙂 😉 😊 😇 🥰 😍 😘 😋 😛 😜 🤪 🤗 🤔 🤨 😐 😑 😶 🙄 😏 😬 😌 😴 😷 🤒 🥳 😎 🤓 😕 😟 😮 😯 😲 😳 🥺 😢 😭 😱 😤 😡 👍 👎 👏 🙌 🙏 🤝 💪 👋 ✌️ 🤞 👌 ❤️ 🧡 💛 💚 💙 💜 🖤 💔 🔥 ✨ 🎉 🎂 🎁 ⭐ ⚡ ☀️ 🌧 ❄️ 🌈 🍕 🍔 🍺 ☕ 🚀 ✅ ❌ ❓ ❗ 💯".split(" ");
$("emoji").addEventListener("click", async () => {
  const pick = await askForm({kind: "choice", title: "Emoji", grid: true, options: EMOJI.map((e) => ({value: e, label: e}))});
  if (!pick) return;
  const box = $("msg"); const at = box.selectionStart || box.value.length;
  box.value = box.value.slice(0, at) + pick + box.value.slice(box.selectionEnd || at);
  box.focus(); box.selectionStart = box.selectionEnd = at + pick.length;
});
// 🖼 Pictures and GIFs: click one to see it big. Zoom with the wheel (at the pointer), a pinch, + / − or a double
// click; drag to move around; ← → for the other pictures on the page. The small preview shows at once, the big
// version (re-encoded, GIFs still moving) replaces it when it's ready.
const lb = {list: [], at: 0, s: 1, x: 0, y: 0, fit: 1, w: 1, h: 1, pts: new Map(), pinch: null, drag: null,
            moved: false, tap: 0, back: null, seq: 0};
function lbCid(img) { const m = /\/res\/img\/([0-9a-f]{64})/.exec(img.getAttribute("src") || ""); return m ? m[1] : ""; }
function markPictures(d) {   // pictures in a page: clickable and reachable with the keyboard
  for (const im of (d ? d.querySelectorAll("img.meme") : [])) {
    if (!lbCid(im)) continue;
    im.tabIndex = 0; im.setAttribute("role", "button"); im.title = "Click to zoom";
    im.setAttribute("aria-label", "Open the picture");
  }
}
function openLightbox(img) {
  lb.list = Array.from(img.ownerDocument.querySelectorAll("img.meme")).filter((i) => lbCid(i));
  lb.at = Math.max(0, lb.list.indexOf(img)); lb.back = img;
  $("lightbox").hidden = false; lbShow(); $("lb-close").focus();
}
function closeLightbox() {
  $("lightbox").hidden = true; lb.seq++; $("lb-img").removeAttribute("src");
  if (lb.back && lb.back.isConnected && lb.back.focus) lb.back.focus();
}
function lbRect() { return $("lb-stage").getBoundingClientRect(); }
function lbAtFit() { return lb.s <= lb.fit + 1e-4; }
function lbComputeFit() { const r = lbRect(); lb.fit = Math.min(1, (r.width - 24) / lb.w, (r.height - 24) / lb.h) || 1; }
function lbApply() {
  const r = lbRect(), W = lb.w * lb.s, H = lb.h * lb.s;
  lb.x = W <= r.width ? (r.width - W) / 2 : Math.min(0, Math.max(r.width - W, lb.x));
  lb.y = H <= r.height ? (r.height - H) / 2 : Math.min(0, Math.max(r.height - H, lb.y));
  $("lb-img").style.transform = `translate(${lb.x}px, ${lb.y}px) scale(${lb.s})`;
  $("lb-zoom").textContent = Math.round(lb.s * 100) + "%";
  $("lb-stage").classList.toggle("zoomed", !lbAtFit());
}
function lbFit() { lbComputeFit(); lb.s = lb.fit; lbApply(); }
function lbZoomAt(scale, px, py) {
  const next = Math.min(Math.max(8, lb.fit * 8), Math.max(lb.fit, scale));
  lb.x = px - (px - lb.x) * (next / lb.s); lb.y = py - (py - lb.y) * (next / lb.s); lb.s = next; lbApply();
}
function lbZoomCenter(factor) { const r = lbRect(); lbZoomAt(lb.s * factor, r.width / 2, r.height / 2); }
function lbShow() {
  const img = lb.list[lb.at]; if (!img) { closeLightbox(); return; }
  const seq = ++lb.seq, el = $("lb-img"), cid = lbCid(img);
  const box = img.closest(".msg-media, .gallery-cell, .gallery-row"), cap = box && box.querySelector(".muted");
  $("lb-caption").textContent = cap ? cap.textContent.trim() : "";
  $("lb-prev").hidden = $("lb-next").hidden = lb.list.length < 2;
  el.onload = () => { if (seq !== lb.seq) return; lb.w = el.naturalWidth || 1; lb.h = el.naturalHeight || 1; lbFit(); loadBig(); };
  el.src = img.getAttribute("src");   // the preview at once …
  function loadBig() {                // … then the big version, keeping what you're looking at
    const big = new Image();
    big.onload = () => {
      if (seq !== lb.seq || $("lightbox").hidden || big.naturalWidth <= lb.w) return;
      const ratio = lb.w / big.naturalWidth, wasFit = lbAtFit();
      el.onload = () => {
        if (seq !== lb.seq) return;
        lb.w = el.naturalWidth; lb.h = el.naturalHeight; lbComputeFit();
        if (wasFit) lbFit(); else { lb.s *= ratio; lbApply(); }
      };
      el.src = big.src;
    };
    big.src = "/res/full/" + cid;
  }
}
function lbStep(delta) { if (lb.list.length > 1) { lb.at = (lb.at + delta + lb.list.length) % lb.list.length; lbShow(); } }
function lbToggleZoom(px, py) {
  if (lbAtFit()) lbZoomAt(Math.max(1, lb.fit * 2.5), px, py); else lbFit();
}
const lbStage = $("lb-stage");
lbStage.addEventListener("wheel", (e) => {
  e.preventDefault();
  const r = lbRect(), dy = e.deltaY * (e.deltaMode === 1 ? 33 : e.deltaMode === 2 ? 400 : 1);
  lbZoomAt(lb.s * Math.pow(1.0018, -dy), e.clientX - r.left, e.clientY - r.top);
}, {passive: false});
lbStage.addEventListener("pointerdown", (e) => {
  lbStage.setPointerCapture(e.pointerId);
  lb.pts.set(e.pointerId, [e.clientX, e.clientY]);
  if (lb.pts.size === 2) {
    const [a, b] = Array.from(lb.pts.values());
    lb.pinch = {d: Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, s: lb.s}; lb.drag = null; lb.moved = true;
  } else if (lb.pts.size === 1) {
    lb.drag = {x: e.clientX, y: e.clientY, ox: lb.x, oy: lb.y}; lb.moved = false;
  }
});
lbStage.addEventListener("pointermove", (e) => {
  if (!lb.pts.has(e.pointerId)) return;
  lb.pts.set(e.pointerId, [e.clientX, e.clientY]);
  const r = lbRect();
  if (lb.pinch && lb.pts.size === 2) {
    const [a, b] = Array.from(lb.pts.values());
    lbZoomAt(lb.pinch.s * Math.hypot(a[0] - b[0], a[1] - b[1]) / lb.pinch.d, (a[0] + b[0]) / 2 - r.left, (a[1] + b[1]) / 2 - r.top);
  } else if (lb.drag) {
    const dx = e.clientX - lb.drag.x, dy = e.clientY - lb.drag.y;
    if (Math.abs(dx) + Math.abs(dy) > 6) lb.moved = true;
    if (!lbAtFit()) { lb.x = lb.drag.ox + dx; lb.y = lb.drag.oy + dy; lbApply(); lbStage.classList.add("dragging"); }
  }
});
function lbPointerUp(e) {
  if (!lb.pts.has(e.pointerId)) return;
  lb.pts.delete(e.pointerId);
  if (lb.pts.size < 2) lb.pinch = null;
  if (lb.pts.size) return;
  lbStage.classList.remove("dragging");
  const drag = lb.drag; lb.drag = null;
  if (!drag || e.type === "pointercancel") return;
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y, r = lbRect();
  if (lb.moved) {   // a swipe on a picture that fits: the next or previous one
    if (lbAtFit() && Math.abs(dx) > 60 && Math.abs(dx) > 1.5 * Math.abs(dy)) lbStep(dx < 0 ? 1 : -1);
    return;
  }
  const now = Date.now();
  if (now - lb.tap < 320) { lb.tap = 0; lbToggleZoom(e.clientX - r.left, e.clientY - r.top); return; }   // double click / tap
  lb.tap = now;
  const ir = $("lb-img").getBoundingClientRect();   // (pointer capture: the target is always the stage — so by position)
  const beside = e.clientX < ir.left || e.clientX > ir.right || e.clientY < ir.top || e.clientY > ir.bottom;
  if (beside && lbAtFit()) {   // a click beside the picture closes (unless it was the first of a double click)
    setTimeout(() => { if (lb.tap === now && !$("lightbox").hidden) closeLightbox(); }, 330);
  }
}
lbStage.addEventListener("pointerup", lbPointerUp);
lbStage.addEventListener("pointercancel", lbPointerUp);
$("lb-prev").addEventListener("click", () => lbStep(-1));
$("lb-next").addEventListener("click", () => lbStep(1));
$("lb-in").addEventListener("click", () => lbZoomCenter(1.5));
$("lb-out").addEventListener("click", () => lbZoomCenter(1 / 1.5));
$("lb-zoom").addEventListener("click", () => {   // fit ⇄ actual size (100 %)
  const r = lbRect();
  if (lbAtFit() && lb.fit < 1) lbZoomAt(1, r.width / 2, r.height / 2); else lbFit();
});
$("lb-close").addEventListener("click", closeLightbox);
window.addEventListener("resize", () => { if (!$("lightbox").hidden) { const fit = lbAtFit(); lbComputeFit(); if (fit) lbFit(); else lbApply(); } });
function lbKeys(e) {   // (runs first while the viewer is open)
  const k = e.key;
  if (k === "Escape") closeLightbox();
  else if (k === "ArrowLeft") lbStep(-1);
  else if (k === "ArrowRight") lbStep(1);
  else if (k === "+" || k === "=") lbZoomCenter(1.5);
  else if (k === "-" || k === "_") lbZoomCenter(1 / 1.5);
  else if (k === "0") lbFit();
  else if (k === "Tab") {   // keep the keyboard inside the viewer
    const tools = Array.from(document.querySelectorAll("#lb-bar button")).filter((b) => !b.hidden);
    const at = tools.indexOf(document.activeElement);
    tools[(at + (e.shiftKey ? -1 : 1) + tools.length) % tools.length].focus();
  } else return;
  e.preventDefault();
}

// 🏷 Stickers: Recent first, then your packs (in the order from Settings → Stickers); search by name; one click sends
let stkData = null, stkPack = 0, stkTarget = "";
function stkShow(on) {
  if (on && !$("gifs").hidden) gifShow(false);
  $("stickerpanel").hidden = !on; $("stickers").setAttribute("aria-expanded", on ? "true" : "false");
  if (on) { stkTarget = iid; $("stkq").value = ""; stkLoad(); $("stkq").focus(); }
}
async function stkLoad() {
  $("stkgrid").innerHTML = '<p class="muted">Loading …</p>';
  try { stkData = await api("/api/stickers"); } catch (e) { stkData = {packs: []}; }
  stkPack = Math.min(stkPack, Math.max(0, (stkData.packs || []).length - 1));
  stkDraw();
}
function stkDraw() {
  const packs = (stkData && stkData.packs) || [], q = $("stkq").value.trim().toLowerCase();
  const tabs = $("stktabs"), grid = $("stkgrid"); tabs.innerHTML = ""; grid.innerHTML = "";
  tabs.hidden = !!q || packs.length < 2;
  packs.forEach((p, i) => {
    const b = document.createElement("button"); b.type = "button"; b.setAttribute("role", "tab");
    b.setAttribute("aria-selected", i === stkPack ? "true" : "false"); b.textContent = (p.recent ? "🕘 " : "") + p.name;
    b.addEventListener("click", () => { stkPack = i; stkDraw(); }); tabs.append(b);
  });
  const shown = q ? packs.filter((p) => !p.recent).flatMap((p) => p.stickers.filter((s) => (s.name + " " + p.name).toLowerCase().includes(q)))
                  : ((packs[stkPack] || {}).stickers || []);
  for (const st of shown) {
    const b = document.createElement("button"); b.type = "button"; b.className = "stk"; b.title = st.name || "Sticker";
    b.setAttribute("aria-label", "Send sticker " + (st.name || ""));
    const img = document.createElement("img"); img.src = st.img; img.alt = ""; img.loading = "lazy"; b.append(img);
    b.addEventListener("click", () => stkSend(st.id)); grid.append(b);
  }
  if (!shown.length) {
    const p = document.createElement("p"); p.className = "muted";
    p.textContent = q ? "No sticker is called that." : packs.length ? "This pack is empty."
      : "No stickers yet. Add your own pictures (GIFs stay animated), or click “🏷 save as sticker” under a picture someone sent.";
    grid.append(p);
  }
}
async function stkSend(id) {
  const target = stkTarget; stkShow(false);
  const r = await api("/api/stickers/send", {iid: target, id});
  for (const l of r.logs || []) toast(l[0], l[1]);
  if (r.error) toast("err", r.error);
  if (target === iid) await loadPage(true, true);
  fetchChats();
}
$("stickers").addEventListener("click", () => stkShow($("stickerpanel").hidden));
$("stk-close").addEventListener("click", () => { stkShow(false); $("stickers").focus(); });
$("stkq").addEventListener("input", stkDraw);
$("stkadd").addEventListener("click", async () => {
  const packs = ((stkData && stkData.packs) || []).filter((p) => !p.recent), pack = packs.length ? (stkData.packs[stkPack] || {}) : {};
  await act("/api/click", {url: "p2p://stickers/add" + (pack.name && !pack.recent ? "/" + encodeURIComponent(pack.name) : "")});
  if (!$("stickerpanel").hidden) stkLoad();
});
$("stkmanage").addEventListener("click", () => { stkShow(false); go("settings_stickers"); });
$("address").addEventListener("keydown", (e) => {
  if (e.key === "Enter") { const text = $("address").value.trim(); if (text) { $("address").value = ""; act("/api/address", {text}); } }
});
$("back").addEventListener("click", () => { if (back.length) { fwd.push(iid); go(back.pop(), false); } });
$("fwd").addEventListener("click", () => { if (fwd.length) { back.push(iid); go(fwd.pop(), false); } });
$("reload").addEventListener("click", () => loadPage(true));
$("menu").addEventListener("click", () => {
  if (window.matchMedia("(max-width: 760px)").matches) document.body.classList.toggle("menu-open");
  else if (document.body.classList.contains("listmode")) {
    // Chats and Settings show their own list, so the sidebar is a slim rail there; ☰ brings the whole tree back
    const wide = document.body.classList.toggle("wide");
    try { localStorage.setItem("zn-listtree", wide ? "1" : "0"); } catch (e) { /* private mode */ }
  } else setRail(!document.body.classList.contains("rail"));
});
$("meter").addEventListener("click", () => {
  const panel = $("traffic"); panel.hidden = !panel.hidden;
  if (!panel.hidden) { if (lastState) drawTraffic(lastState); $("traffic-close").focus(); }
});
$("traffic-close").addEventListener("click", () => { $("traffic").hidden = true; $("meter").focus(); });
$("status").addEventListener("click", () => go("settings_doctor"));
$("details-btn").addEventListener("click", () => setDetails(!detailsOn));
$("later").addEventListener("click", sendLater);
$("list").addEventListener("click", () => { listClick = true; }, true);   // an item of the list: open it, not the list again
$("up").addEventListener("click", () => { const root = listRoot(iid); if (root) go(root); });
window.matchMedia("(max-width: 760px)").addEventListener("change", applyPhone);

// -- install on a phone (the browser's own prompt; iPhone: Share → Add to Home Screen) ----------------------------
let installPrompt = null;
function installDismissed() { try { return localStorage.getItem("zn-install") === "no"; } catch (e) { return false; } }
function showInstall() {
  const box = $("install");
  const standalone = window.matchMedia("(display-mode: standalone)").matches || navigator.standalone;
  const ios = /iphone|ipad|ipod/i.test(navigator.userAgent);
  if (local || standalone || installDismissed() || !isPhone() || (!installPrompt && !ios)) { box.hidden = true; return; }
  box.innerHTML = '<span class="grow"><b>Install ZeroNode on this phone</b><span></span></span>';
  box.querySelector(".grow span").textContent = installPrompt ? "Opens like an app, full screen." : "Tap Share, then “Add to Home Screen”.";
  if (installPrompt) {
    const b = document.createElement("button"); b.type = "button"; b.className = "primary"; b.textContent = "Install";
    b.addEventListener("click", async () => { installPrompt.prompt(); await installPrompt.userChoice.catch(() => null);
      installPrompt = null; box.hidden = true; });
    box.append(b);
  }
  const x = document.createElement("button"); x.type = "button"; x.className = "icon-btn"; x.innerHTML = icon("close", 18);
  x.setAttribute("aria-label", "Not now");
  x.addEventListener("click", () => { try { localStorage.setItem("zn-install", "no"); } catch (e) { /* private mode */ } box.hidden = true; });
  box.append(x);
  box.hidden = false;
}
window.addEventListener("beforeinstallprompt", (e) => { e.preventDefault(); installPrompt = e; showInstall(); });
$("details-close").addEventListener("click", () => setDetails(false));
for (const b of document.querySelectorAll("#detail button")) {
  b.addEventListener("click", async () => {
    applyLook({detail: b.dataset.detail});
    await act("/api/click", {url: "p2p://set/detail_level/" + b.dataset.detail});
  });
}
$("power").addEventListener("click", async () => {
  if (local) {
    const sure = await askForm({kind: "confirm", title: "Quit ZeroNode?", prompt: "Messages, downloads and your websites stop until you start it again."});
    if (sure) { await api("/api/quit", {}); document.body.innerHTML = '<p style="padding:40px">ZeroNode has stopped. You can close this window.</p>'; }
  } else { await api("/api/logout", {}); location.reload(); }
});
document.addEventListener("keydown", onKeys);
for (const target of [$("composer"), document.body]) {
  target.addEventListener("dragover", (e) => { e.preventDefault(); if (composerOn) $("composer").classList.add("drag"); });
  target.addEventListener("dragleave", () => $("composer").classList.remove("drag"));
}
document.addEventListener("drop", async (e) => {
  e.preventDefault(); $("composer").classList.remove("drag");
  if (!composerOn || !e.dataTransfer.files.length) return;
  for (const f of e.dataTransfer.files) { const t = await uploadFile(f); if (t) await sendMessage({upload: t}); }
});

(async () => {
  const s = await api("/api/session");
  csrf = s.csrf; local = !!s.local; canPick = !!s.pick; deviceName = s.device || ""; profiles = s.profiles || [];
  applyLook(s);
  $("power").setAttribute("aria-label", local ? "Quit ZeroNode" : "Sign out");
  $("power").title = local ? "Quit ZeroNode" : "Sign out";
  let rail = false;
  try { rail = localStorage.getItem("zn-rail") === "1"; } catch (e) { /* private mode */ }
  try { document.body.classList.toggle("wide", localStorage.getItem("zn-listtree") === "1"); } catch (e) { /* private mode */ }
  setRail(rail);
  buildNav(s.nav || []);
  let start = location.hash ? decodeURIComponent(location.hash.slice(1)) : (s.start || "home");
  if (start === "last") { try { start = localStorage.getItem("zn-last") || "home"; } catch (e) { start = "home"; } }
  await go(start, false);
  if (!local && "serviceWorker" in navigator && window.isSecureContext) {
    navigator.serviceWorker.register("/sw.js").catch(() => { /* e.g. a certificate the browser doesn't trust */ });
  }
  showInstall();
  pollState();
  setInterval(pollState, 2000);
  setInterval(pollPage, 3000);
})();
"""

# The pages themselves (shown in the frame) in the new window and the web interface. The classic window keeps its own
# style (its page engine only understands older CSS); these classes are the same ones, so nothing else changes.
PAGE_CSS = THEME_CSS + """
*{box-sizing:border-box}html{font-size:100%}
body{margin:0;background:var(--bg);color:var(--text);font:0.875rem/1.55 var(--font);
padding:8px 0 28px}
body>h2:first-child{display:none}
h2{font-size:1.3rem;margin:18px 28px 6px}
h3{margin:26px 28px 8px;font-size:.78rem;font-weight:700;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
p{margin:10px 28px;line-height:1.6}
a{color:var(--accent-text);text-decoration:none}a:hover{text-decoration:underline}
a:focus-visible,summary:focus-visible{outline:3px solid var(--focus);outline-offset:2px;border-radius:4px}
b{color:var(--text)}
ul{margin:8px 28px;padding-left:20px}li{margin:4px 0}
ul.actions{list-style:none;padding:0;display:flex;flex-wrap:wrap;gap:8px}ul.actions li{margin:0}
ul.actions a{display:inline-flex;align-items:center;gap:6px;min-height:38px;padding:0 14px;border-radius:10px;background:var(--raised);
border:1px solid var(--line);color:var(--text)}ul.actions a:hover{border-color:var(--accent);text-decoration:none}
table{margin:10px 28px;border-collapse:collapse;width:calc(100% - 56px);max-width:1100px}
td{padding:9px 14px 9px 0;vertical-align:top;border-bottom:1px solid var(--line-soft)}
th{color:var(--muted);font-size:.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.05em;text-align:left;
padding:8px 14px 8px 0;border-bottom:1px solid var(--line)}
tr:hover td{background:color-mix(in srgb,var(--raised) 45%,transparent)}
table.kv td.k{width:32%;color:var(--muted);white-space:normal}
.k{color:var(--muted)}.v{color:var(--text)}
.empty{color:var(--muted);margin:14px 28px;padding:18px;border:1px dashed var(--line);border-radius:12px;text-align:center}
.muted{color:var(--muted)}.warn{color:var(--warn-ink);margin:10px 28px}
.mono{font-family:"JetBrains Mono","Cascadia Mono",ui-monospace,Menlo,Consolas,monospace;font-size:.78rem;word-break:break-all;color:var(--soft)}
.v.mono{color:var(--text)}
.footer{color:var(--muted);font-size:.72rem;margin:30px 28px 0;padding-top:12px;border-top:1px solid var(--line-soft)}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;margin:12px 28px;padding:16px 18px}
.card p,.card ul,.card table{margin-left:0;margin-right:0}.card>h3:first-child{margin-top:0;margin-left:0}
.card-head{display:block;margin-bottom:4px}.card-title{font-size:1rem;font-weight:700}
.card-meta{font-size:.75rem;margin-bottom:6px;color:var(--muted)}.card-body{line-height:1.6;margin:6px 0;white-space:pre-wrap}
.card-actions{font-size:.8rem;margin-top:8px}
.flair{display:inline-block;border:1px solid var(--accent-text);border-radius:6px;padding:1px 8px;font-size:.7rem;margin-right:6px}
.tag{display:inline-block;color:var(--muted);font-size:.72rem;margin-right:6px}
.comment{border-left:2px solid var(--line);padding:6px 0 6px 12px;margin:8px 0}.comment-body{margin-top:2px;white-space:pre-wrap}
.hit{color:var(--warn-ink)}
.chat{margin:6px 20px 14px}
.msg{padding:3px 10px;border-radius:8px}.msg:hover{background:var(--panel)}
.msg-head{margin-top:12px;margin-bottom:2px}.msg-author{font-weight:700;font-size:.92rem}
.msg-time,.msg-status{color:var(--muted);font-size:.72rem;margin-left:8px}
.msg-body{line-height:1.55;white-space:pre-wrap;overflow-wrap:anywhere}
.msg-file{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:10px 14px;margin:6px 0;max-width:560px}
.msg-media{margin:6px 0}.meme{border:1px solid var(--line);border-radius:10px;max-width:min(420px,100%);height:auto}
img.meme{cursor:zoom-in}img.meme:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
.gallery-cell{display:inline-block;vertical-align:top;width:230px;margin:6px 8px 10px 0}.gallery-row{margin:4px 0 8px}
.emoji{vertical-align:middle}
.emo{font-family:"Noto Color Emoji","Apple Color Emoji","Segoe UI Emoji","Twemoji Mozilla",sans-serif;font-size:1.15em}
.day{color:var(--muted);font-size:.72rem;text-align:center;margin:18px 0 6px}
.chat-head{position:sticky;top:0;z-index:5;background:var(--bg);border-bottom:1px solid var(--line);padding:8px 28px 8px;margin:-8px 0 6px}
.chat-head p,.chat-head h3{margin-left:0;margin-right:0}.chat-head p{margin-top:4px;margin-bottom:4px}
.chat-more summary{cursor:pointer;color:var(--accent-text);margin:4px 0;width:max-content}
.chat-more .more-body{max-height:55vh;overflow:auto;padding-bottom:6px}
[data-messages="bubbles"] .chat{display:flex;flex-direction:column;align-items:flex-start}
[data-messages="bubbles"] .chat>.day,[data-messages="bubbles"] .chat>p{align-self:stretch}
[data-messages="bubbles"] .msg{max-width:min(78%,660px);background:var(--raised);border-radius:16px 16px 16px 6px;padding:6px 12px 7px;margin:2px 0}
[data-messages="bubbles"] .msg.first{margin-top:10px}[data-messages="bubbles"] .msg:hover{background:var(--raised)}
[data-messages="bubbles"] .msg.mine{align-self:flex-end;background:var(--select);border-radius:16px 16px 6px 16px}
[data-messages="bubbles"] .msg-head{margin-top:0}[data-messages="bubbles"] .msg.mine .msg-author{display:none}
[data-messages="bubbles"] .msg.mine .msg-time{margin-left:0}
[data-density="compact"] body{line-height:1.45}[data-density="compact"] p{margin:6px 28px}
[data-density="compact"] td{padding:5px 12px 5px 0}[data-density="compact"] h3{margin:16px 28px 6px}
[data-density="compact"] .msg-head{margin-top:6px}[data-density="compact"] .card{padding:10px 14px;margin:8px 28px}
[data-density="compact"] ul.actions a{min-height:32px}
.sw{display:inline-block;width:20px;height:20px;border-radius:10px;vertical-align:middle;box-shadow:inset 0 0 0 1px #0003}
a.swatch{display:inline-flex;padding:3px;border-radius:14px;border:2px solid transparent;margin-right:2px}
a.swatch.on{border-color:var(--text)}a.swatch:hover{border-color:var(--accent)}
.presets{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:10px;margin:10px 28px;max-width:1100px}
a.preset{display:block;padding:12px 14px;border:1px solid var(--line);border-radius:12px;background:var(--panel);color:var(--text)}
a.preset:hover{border-color:var(--accent);text-decoration:none}a.preset.on{border-color:var(--accent);background:var(--select)}
a.preset .muted{display:block;font-size:.78rem;margin-top:4px}
.sw-light{box-shadow:inset 0 0 0 4px #F5F7FB,inset 0 0 0 5px #0003}.sw-contrast{background:#FFD400!important;box-shadow:inset 0 0 0 4px #000}
.card.preview{max-width:620px}.card.preview .chat{margin:0}
table.navorder{max-width:520px}table.navorder td:nth-child(2),table.navorder td:nth-child(3){width:70px}
.sw-blue{background:#3B82F6}
.sw-violet{background:#8B5CF6}
.sw-green{background:#22A55B}
.sw-teal{background:#2DD4BF}
.sw-orange{background:#F59E0B}
.sw-pink{background:#EC4899}
.sw-red{background:#EF4444}
.qr{background:#fff;padding:8px;border-radius:10px}
details.tech-more{margin:10px 28px}details.tech-more summary{cursor:pointer;color:var(--accent-text);width:max-content}
.welcome{margin-top:18px}
p.tabs{margin-top:16px;padding-bottom:10px;border-bottom:1px solid var(--line);font-size:.95rem}
p.tabs b{color:var(--text);border-bottom:2px solid var(--accent-text);padding-bottom:9px}
.cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px;margin:12px 28px}.cols .card{margin:0}
.card h3:first-child{margin:0 0 10px}.card .actions{margin-left:0}
table.bars{width:100%;margin:6px 0 0}table.bars td{border:0;padding:4px 10px 4px 0}
.bar{height:6px;border-radius:3px;overflow:hidden}
.card table{width:100%}
.chat-more{display:none}.classic-only{display:none}
.card.lp{margin:6px 0 4px;padding:10px 14px;max-width:520px;border-left:3px solid var(--accent)}
.card.lp .lp-kind{font-size:.72rem;color:var(--muted)}.card.lp b{color:var(--accent-text)}
.msg-body a{overflow-wrap:anywhere}
.card.sched{border-left:3px solid var(--warn);margin:10px 20px}
video.player{display:block;width:calc(100% - 56px);max-width:1000px;max-height:70vh;margin:10px 28px;border-radius:12px;
background:#000}audio.player{display:block;width:calc(100% - 56px);max-width:640px;margin:10px 28px}
audio.voice{width:min(320px,70vw);height:36px;vertical-align:middle}
.sticker-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(130px,1fr));gap:10px;margin:8px 28px 18px}
.sticker-card{display:flex;flex-direction:column;align-items:center;gap:4px;padding:10px 6px;border:1px solid var(--line);
border-radius:12px;text-align:center;min-width:0}.sticker-card img.sticker{width:88px;height:88px;object-fit:contain}
.sticker-card b{font-size:.85rem;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.sticker-tools{display:flex;flex-wrap:wrap;justify-content:center;gap:2px 8px;font-size:.95rem}
.sticker-tools a{text-decoration:none}.sticker-pack-tools{margin-top:-4px}
.role-dot{display:inline-block;width:10px;height:10px;border-radius:5px;margin-right:7px;vertical-align:baseline}
.chips{display:flex;flex-wrap:wrap;gap:8px;align-items:center}
.chips input{min-width:220px;background:var(--sunken);color:var(--text);border:1px solid var(--line);border-radius:10px;padding:7px 11px;font:inherit}
a.chip{display:inline-flex;align-items:center;min-height:32px;padding:0 12px;border-radius:16px;border:1px solid var(--line);color:var(--soft)}
a.chip.on{background:var(--select);border-color:var(--accent);color:var(--text);font-weight:600}a.chip:hover{text-decoration:none;border-color:var(--accent)}
tr.filtered{display:none}tr.picked td{background:var(--select)}
input.pick{width:18px;height:18px;accent-color:var(--accent)}
.thumbs{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:6px;margin:6px 28px}
.thumbs .thumb img{width:100%;aspect-ratio:1/1;object-fit:cover;border-radius:8px;border:0}
.avatar{display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:13px;background:var(--raised);
border:1px solid var(--line);font-weight:700;vertical-align:middle}
.avatar.big{width:44px;height:44px;border-radius:22px;font-size:1.2rem;margin-right:8px}.avatar.sq{border-radius:10px}
html[data-detail="simple"] .tech{display:none!important}
html[data-detail="advanced"] details.tech-more>summary{display:none}
"""
