# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 The ZeroNode authors
"""The web interface's own page, styles and script (no external files, no inline scripts — see the CSP in webui)."""

LOGIN_HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer"><title>Sign in — {{TITLE}}</title><link rel="stylesheet" href="/app.css"></head>
<body class="login"><form id="login" class="card-login" autocomplete="off">
<h1>🛰 ZeroNode</h1><p class="muted">{{TITLE}}</p>
<label for="pw">Web interface password</label><input id="pw" type="password" autofocus required>
<button type="submit">Sign in</button><p id="err" class="err" role="alert"></p>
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
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer"><title>{{TITLE}}</title><link rel="stylesheet" href="/app.css"></head>
<body><header id="top">
<button id="menu" title="Menu" aria-label="Menu">☰</button><button id="back" title="Back">◀</button>
<button id="fwd" title="Forward">▶</button><button id="reload" title="Reload">⟳</button>
<input id="address" placeholder="Search, a zn:// address or a contact link" autocomplete="off" spellcheck="false">
<span id="badge" hidden></span><button id="logout" title="Sign out">⏻</button></header>
<nav id="side" aria-label="Pages"></nav>
<main><div id="pagetitle"></div><iframe id="view" title="Page" sandbox="allow-same-origin"></iframe>
<form id="composer" hidden><button type="button" id="attach" title="Send a file">📎</button>
<textarea id="msg" rows="1" placeholder="Message (Enter sends, Shift+Enter = new line)"></textarea>
<button type="submit" id="send">Send</button></form></main>
<div id="toasts" aria-live="polite"></div>
<div id="modal" hidden><form id="mform"><h3 id="mtitle"></h3><p id="mtext"></p><div id="mfields"></div>
<div class="mbuttons"><button type="button" id="mcancel">Cancel</button><button type="submit" id="mok">OK</button></div>
</form></div><input type="file" id="filepick" hidden><script src="/app.js"></script></body></html>
"""

APP_CSS = """:root{--bg:#10131a;--panel:#171b24;--line:#2a3140;--text:#e6e9ef;--muted:#8b93a7;--accent:#4fb3ff;--ok:#5ad08a;
--err:#ff6b6b;--amber:#ffb454}
*{box-sizing:border-box}html,body{margin:0;height:100%;background:var(--bg);color:var(--text);
font:14px/1.45 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
button{background:var(--panel);color:var(--text);border:1px solid var(--line);border-radius:6px;padding:6px 10px;cursor:pointer;font:inherit}
button:hover{border-color:var(--accent)}input,textarea{background:#0b0e13;color:var(--text);border:1px solid var(--line);
border-radius:6px;padding:7px 9px;font:inherit}input:focus,textarea:focus{outline:none;border-color:var(--accent)}
body:not(.login){display:grid;grid-template-columns:230px 1fr;grid-template-rows:auto 1fr;height:100vh}
#top{grid-column:1/3;display:flex;gap:6px;align-items:center;padding:8px;background:var(--panel);border-bottom:1px solid var(--line)}
#address{flex:1;min-width:0}#badge{background:var(--err);color:#fff;border-radius:10px;padding:1px 8px;font-weight:600}
#side{overflow:auto;background:var(--panel);border-right:1px solid var(--line);padding:8px 0}
#side a{display:block;padding:6px 14px;color:var(--text);text-decoration:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#side a.child{padding-left:30px;color:var(--muted)}#side a.on{background:#1f2633;color:var(--accent)}
#side a:hover{background:#1b2130}main{display:flex;flex-direction:column;min-height:0;min-width:0}
#pagetitle{padding:8px 16px;color:var(--amber);font-weight:600;border-bottom:1px solid var(--line)}
#view{flex:1;border:0;width:100%;background:var(--bg)}
#composer{display:flex;gap:6px;padding:8px;border-top:1px solid var(--line);background:var(--panel)}
#composer[hidden]{display:none}#msg{flex:1;resize:none;max-height:160px}
#toasts{position:fixed;right:14px;bottom:70px;display:flex;flex-direction:column;gap:6px;max-width:min(460px,90vw);z-index:5}
.toast{background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--accent);padding:8px 12px;border-radius:6px;
box-shadow:0 4px 18px #0008;word-wrap:break-word}.toast.err{border-left-color:var(--err)}.toast.ok{border-left-color:var(--ok)}
#modal{position:fixed;inset:0;background:#000a;display:flex;align-items:center;justify-content:center;z-index:9}
#modal[hidden]{display:none}#mform{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:18px;
width:min(560px,94vw);max-height:90vh;overflow:auto}#mform h3{margin:0 0 6px;color:var(--amber)}
#mfields input,#mfields textarea{width:100%;margin:6px 0}#mfields textarea{min-height:180px}
.mbuttons{display:flex;justify-content:flex-end;gap:8px;margin-top:10px}#mok{background:#1f6feb;border-color:#1f6feb}
.copybox{width:100%;font-family:monospace}
body.login{display:flex;align-items:center;justify-content:center;height:100vh}
.card-login{background:var(--panel);border:1px solid var(--line);border-radius:12px;padding:26px;width:min(380px,92vw)}
.card-login h1{margin:0}.card-login input{width:100%;margin:8px 0 12px}.card-login button{width:100%}
.muted{color:var(--muted)}.small{font-size:12px}.err{color:var(--err);min-height:1em}
@media (max-width:760px){body:not(.login){grid-template-columns:1fr}#side{position:fixed;top:52px;bottom:0;left:0;width:240px;
z-index:4;display:none}body.menu-open #side{display:block}}
@media (min-width:761px){#menu{display:none}}
"""

APP_JS = r""""use strict";
const $ = (id) => document.getElementById(id);
const frame = $("view");
let csrf = "", iid = "home", digest = "", back = [], fwd = [], busy = false, composerOn = false;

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
  $("badge").hidden = !p.unread; $("badge").textContent = p.unread || "";
  composerOn = !!p.composer; $("composer").hidden = !composerOn;
  for (const a of $("side").querySelectorAll("a")) a.classList.toggle("on", a.dataset.iid === iid);
}

async function loadPage(keepScroll) {
  const p = await api("/api/page?iid=" + encodeURIComponent(iid));
  digest = p.digest || ""; iid = p.iid || iid; setMeta(p);
  const doc = frameDoc();
  const y = keepScroll && doc && doc.scrollingElement ? doc.scrollingElement.scrollTop : 0;
  frame.onload = () => {
    const d = frameDoc(); if (!d) return;
    d.addEventListener("click", onFrameClick);
    if (d.scrollingElement) d.scrollingElement.scrollTop = composerOn && !keepScroll ? 1e9 : y;
  };
  frame.src = "/view?iid=" + encodeURIComponent(iid) + "&t=" + Date.now();
}

async function go(next, remember = true) {
  if (remember && next !== iid) { back.push(iid); fwd = []; }
  iid = next; history.replaceState(null, "", "#" + encodeURIComponent(iid));
  document.body.classList.remove("menu-open");
  await loadPage(false);
}

function onFrameClick(e) {
  const a = e.target.closest ? e.target.closest("a") : null;
  if (!a) return;
  e.preventDefault();
  const href = a.getAttribute("href") || "";
  if (href && href !== "#") act("/api/click", {url: href});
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
  if (r.nav && r.nav !== iid) await go(r.nav); else await loadPage(true);
}

function download(url) { const a = document.createElement("a"); a.href = url; a.download = ""; document.body.append(a); a.click(); a.remove(); }

async function showCopy(text) {
  try { await navigator.clipboard.writeText(text); toast("ok", "Copied: " + text.slice(0, 80)); return; } catch (e) { /* fall through */ }
  await ask({kind: "copy", title: "Copy this", prompt: "Select it and copy (Ctrl+C):", initial: text});
}

async function uploadFile(file) {
  toast("", "Uploading " + file.name + " …");
  const r = await fetch("/api/upload?name=" + encodeURIComponent(file.name),
    {method: "POST", headers: {"X-ZN-CSRF": csrf, "Content-Type": "application/octet-stream"}, body: file});
  if (!r.ok) { toast("err", "Upload failed."); return ""; }
  return (await r.json()).token;
}

function pickFiles(multiple) {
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

function ask(need) {
  // A question the app would ask in a dialog: the answer goes back and the same click runs again with it.
  if (need.kind === "file" || need.kind === "files") {
    return pickFiles(need.kind === "files").then((t) => need.kind === "files" ? t : (t[0] || ""));
  }
  return new Promise((resolve) => {
    $("mtitle").textContent = need.title || "ZeroNode"; $("mtext").textContent = need.prompt || "";
    const fields = $("mfields"); fields.innerHTML = "";
    let get = () => null, cancelValue = null;
    if (need.kind === "confirm") {
      $("mok").textContent = "Yes"; $("mcancel").textContent = "No"; get = () => true; cancelValue = false;
    } else if (need.kind === "compose") {
      $("mok").textContent = "Save"; $("mcancel").textContent = "Cancel";
      let title = null;
      if (need.title_field) { title = document.createElement("input"); title.placeholder = "Title"; title.value = (need.initial || {}).title || ""; fields.append(title); }
      const body = document.createElement("textarea"); body.placeholder = "Text (**bold**, *italic*, - lists, ## headings)";
      body.value = (need.initial || {}).body || ""; fields.append(body);
      get = () => ({title: title ? title.value : "", body: body.value});
    } else {
      $("mok").textContent = "OK"; $("mcancel").textContent = need.kind === "copy" ? "Close" : "Cancel";
      const input = document.createElement("input");
      input.type = need.secret ? "password" : (need.kind === "int" ? "number" : "text");
      input.value = need.initial == null ? "" : String(need.initial);
      if (need.kind === "copy") { input.readOnly = true; input.className = "copybox"; }
      if (need.kind === "folder") input.placeholder = "/path/to/folder on the computer running ZeroNode";
      fields.append(input);
      get = () => need.kind === "int" ? (input.value === "" ? null : Number(input.value)) : input.value;
      cancelValue = need.kind === "folder" ? "" : null;
    }
    $("modal").hidden = false;
    const first = fields.querySelector("input,textarea"); if (first) { first.focus(); if (first.select) first.select(); }
    const done = (value) => { $("modal").hidden = true; $("mform").onsubmit = null; $("mcancel").onclick = null; resolve(value); };
    $("mform").onsubmit = (e) => { e.preventDefault(); done(get()); };
    $("mcancel").onclick = () => done(cancelValue);
  });
}

async function poll() {
  if (busy || document.hidden || !$("modal").hidden) return;
  try {
    const p = await api("/api/page?iid=" + encodeURIComponent(iid) + "&digest=" + encodeURIComponent(digest));
    $("badge").hidden = !p.unread; $("badge").textContent = p.unread || "";
    if (!p.same) {
      const d = frameDoc();
      const sel = d && d.getSelection && String(d.getSelection());
      if (!sel) await loadPage(true);
    }
  } catch (e) { /* offline for a moment */ }
}

function buildNav(items) {
  const side = $("side"); side.innerHTML = "";
  for (const it of items) {
    const a = document.createElement("a"); a.textContent = it.label; a.href = "#" + encodeURIComponent(it.iid);
    a.dataset.iid = it.iid; if (it.child) a.className = "child";
    a.addEventListener("click", (e) => { e.preventDefault(); go(it.iid); });
    side.append(a);
  }
}

async function sendMessage(upload) {
  const text = $("msg").value;
  if (!text.trim() && !upload) return;
  $("msg").value = "";
  const r = await api("/api/send", {iid, text, upload: upload || ""});
  for (const l of r.logs || []) toast(l[0], l[1]);
  if (r.error) toast("err", r.error);
  await loadPage(false);
}

$("composer").addEventListener("submit", (e) => { e.preventDefault(); sendMessage(""); });
$("msg").addEventListener("keydown", (e) => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); sendMessage(""); } });
$("attach").addEventListener("click", async () => { const t = await pickFiles(false); if (t[0]) sendMessage(t[0]); });
$("address").addEventListener("keydown", (e) => {
  if (e.key === "Enter") { const text = $("address").value.trim(); if (text) { $("address").value = ""; act("/api/address", {text}); } }
});
$("back").addEventListener("click", () => { if (back.length) { fwd.push(iid); go(back.pop(), false); } });
$("fwd").addEventListener("click", () => { if (fwd.length) { back.push(iid); go(fwd.pop(), false); } });
$("reload").addEventListener("click", () => loadPage(true));
$("menu").addEventListener("click", () => document.body.classList.toggle("menu-open"));
$("logout").addEventListener("click", async () => { await api("/api/logout", {}); location.reload(); });
document.addEventListener("dragover", (e) => e.preventDefault());
document.addEventListener("drop", async (e) => {
  e.preventDefault();
  if (!composerOn || !e.dataTransfer.files.length) return;
  for (const f of e.dataTransfer.files) { const t = await uploadFile(f); if (t) await sendMessage(t); }
});

(async () => {
  const s = await api("/api/session");
  csrf = s.csrf; buildNav(s.nav || []);
  const start = location.hash ? decodeURIComponent(location.hash.slice(1)) : "home";
  await go(start, false);
  setInterval(poll, 3000);
})();
"""
