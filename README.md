# ZeroNode P2P

ZeroNode is a privacy-first, serverless peer-to-peer desktop app (`zeronode.py` plus a few helper modules):
private chat, encrypted file sharing, private groups with chat/forum, websites that exist only inside the
network, and a built-in Tor so your IP address stays hidden.

> Version `8.0.0-alpha`. Covered by 218 automated checks, a 150-step live test between real nodes, a fuzzer and a
> UI test that drives the real window — but it has not had an external security audit yet; treat it as alpha
> software.

**License:** GNU GPL v3.0 or later — free software, provided **without any warranty** (see [`LICENSE`](LICENSE)).
**Use it responsibly:** you are responsible for what you share and must follow the laws where you live. ZeroNode
has no servers; its authors can't see or control what people do with it. See [`docs/LEGAL.md`](docs/LEGAL.md).

---

## Quick start

**Users:** download the app for your system, start it, done. Tor is built in.

| System | File | Start |
|---|---|---|
| Windows | `ZeroNode-windows-x86_64.exe` | double-click (if SmartScreen warns: *More info → Run anyway*) |
| Linux | `ZeroNode-x86_64.AppImage` | `chmod +x ZeroNode-x86_64.AppImage`, then double-click |

How to use it: **[docs/USER_GUIDE.md](docs/USER_GUIDE.md)** (also inside the app: ❓ Help or F1).

**From source:**

```bash
./start-zeronode.sh          # Linux   (same as: python3 zeronode.py)
                             # macOS:   double-click ZeroNode.command
                             # Windows: double-click ZeroNode.bat
```

That's all. Only **Python 3.11+** has to be installed; the first start does everything else by itself:

1. **Python libraries** (`cryptography`, `blake3`, `tkinterweb`, `Pillow`) are installed into a private folder
   (`~/.zeronode/python-env`), nothing system-wide, and ZeroNode restarts in it. (Skipped if they're
   already installed.)
2. **Tk** (the GUI toolkit) is installed with your system's package manager if it's missing; you're
   asked for your password. On Windows/macOS it comes with the python.org installer.
3. **Tor** is downloaded from `dist.torproject.org`, its signature checked against the pinned Tor
   Project key (with `gpg` if you have it, otherwise a built-in verifier, so nothing extra to
   install), and started; ZeroNode goes online by itself when it's ready.
4. **Data from an older ZeroNode** is upgraded automatically (see [Upgrading](#upgrading-from-an-older-version)).

Tor security updates are then applied automatically too (downloaded through Tor, verified).

Start it from a normal terminal or the launcher, not from the built-in terminal of a Flatpak editor
(e.g. VSCodium/VS Code from Flathub): that sandbox has its own Python without Tk.

---

## What it does

- **Tor-only by default.** All peer traffic goes to `.onion` addresses through ZeroNode's own private
  Tor; every listener is bound to `127.0.0.1`. Nothing leaves the machine except through Tor.
- **Encrypted, authenticated sessions** (protocol `ZNP2P/3`): signed handshakes, forward secrecy,
  every message ChaCha20-Poly1305-encrypted with replay protection.
- **File sharing:** content-addressed (BLAKE3 Merkle roots), verified chunk by chunk, downloaded from
  several peers and over several Tor circuits in parallel, resumable after a restart.
- **Metadata scrubbing before sharing:** photos (incl. iPhone HEIC GPS), videos, audio, Office/
  OpenDocument, PDF, ZIP.
- **Private groups:** encrypted chat, forum, governance, ratio policies. Group traffic only goes to
  peers that have proven membership, so outsiders don't even learn that a group exists.
- **Swarm discovery:** peers pass on each other's signed onion addresses, so you find the whole
  network from a single contact.
- **Friends & private chat:** add a friend by pasting their contact link (or scanning its QR code); Discord-style
  chat with emoji, inline memes, voice messages, files sent to one friend only, replies, reactions, edit/delete for
  both sides, pins, search, delivery receipts, disappearing messages and desktop notifications.
- **Offline delivery through friends:** messages for an offline friend are sealed for them alone and left with up
  to three mutual friends, who hand them over later without being able to read them.
- **Verify friends** with a 60-digit safety code / QR code; **shared folders** that stay in sync with a friend.
- **Privacy screen (on by default):** addresses, contact/invite links, QR codes, safety codes and paths are masked
  on screen, in the log and in the terminal until you press 👁 (60 s) — safe for streaming and screen sharing.
- **ZeroNode search:** owners make sites and groups searchable; signed, proof-of-work "search cards" spread through
  the swarm and every node searches its own directory — queries never leave your computer. Groups can be open or
  "ask to join".
- **Groups:** polls, events with RSVPs, owner/admin moderation (signed, checked by every member), group-wide
  disappearing messages, members-only websites.
- **Also:** follow sites (notified on new versions), blog post comments, sticker packs, opt-in typing indicator
  and read receipts, files up to 2 MB through the sealed mailbox, a connection doctor and a local data-usage meter.
- **More:** auto-lock and a deniable decoy password; full encrypted backup; group chats with replies, reactions,
  edit/delete, pins, search and voice; search across all chats; introducing friends to each other; a website
  guestbook; whole folders shared as one item; friend-request spam protection (proof-of-work + rate limits);
  window translations (de/es/fr/hu); keyboard navigation and read-aloud.
- **Privacy controls:** invisible mode, stealth mode (Tor client authorization: only friends can reach you),
  password-encrypted profile, emergency wipe, separate profiles (switch from the sidebar), Tor bridges in Settings;
  any chat exported with its files as a readable .zip.
- **Websites inside ZeroNode:** publish a folder as a static website that exists only inside the ZeroNode
  network (no server, no web or onion address), shared with everyone on ZeroNode, friends only or the members of
  one private group, and
  open the sites people share with you — without scripts. Visitors keep verified copies, so sites stay up
  while their owner is offline; owner-signed versions mean the newest version always wins. A built-in blog maker
  (Markdown), bookmarks and site search.
- **No servers:** peers find each other through bootstrap onion addresses you exchange, signed peer
  exchange (PEX) and seed announcements.
- **Safe by design for downloads:** programs from peers are never opened; other files get a built-in
  safe preview or a clear warning before an external app could reveal your IP.

---

## Running it

### First run

1. If no Tor is found, ZeroNode downloads the Tor Expert Bundle for your OS from
   `dist.torproject.org` and verifies its signature against the pinned **Tor Browser Developers**
   key (`EF6E 286D DA85 EA2A 4BA7 DE68 4E2C 6E87 9329 8290`). Unverified downloads are discarded, and
   a failed download is retried every 10 minutes. This one download uses your normal connection, so
   your network can see that you downloaded Tor. (`--no-auto-tor` turns this off; then use
   `--install-tor` or *Settings → Privacy & Transport → Download & verify Tor*.)
2. ZeroNode then starts a private Tor (random loopback ports, cookie auth, owned by ZeroNode
   so it exits when ZeroNode does), waits for it to bootstrap and publishes your onion address.
3. *Settings → Node Identity* shows your **bootstrap line** (`xxxx.onion:9944`). Give it to friends;
   paste theirs into the **address bar** or *Privacy & Transport → Add bootstrap peer*.

### Everyday use

The window works like a browser: **tabs**, **back/forward/reload/home**, and an **address bar** that
accepts:

| You type | ZeroNode does |
|---|---|
| `xxxx.onion` or `xxxx.onion:9944` | connects to that peer |
| a 64-character content id | downloads it from whoever has it |
| `zn://peers`, `zn://transfers`, … or just `peers` | opens that page (every page has a `zn://` address) |
| `p2p://…` / `magnet:` links | handles them like a clicked link |
| anything else | searches your files, what peers advertise, your groups and peers, all on this device |

**Swarm discovery:** you only need one contact. Connected peers regularly swap a random sample of
the signed onion addresses they know, so everyone gradually learns about everyone. ZeroNode keeps 8
connections and dials others when needed (for example, peers that have a file you want).
- Entries are signed by their owner, so nobody can fake or alter someone else's address. Entries
  expire after an hour unless the owner keeps announcing.
- One peer can introduce at most 64 new addresses per 10 minutes (anti-flooding). Your saved
  peers are always reconnected, whatever strangers send.
- At most 64 connections are accepted; saved peers are always let in.
- Only onion addresses are shared, never IPs. `--unlisted` asks peers not to pass your address
  on (honest peers respect it; anyone you connect to still knows it).

**Private groups stay private.** When two peers connect, each proves which of its groups it is in
with a code derived from the group key and that one connection. Only another member can recognise
it, it changes every connection (so it can't be tracked), and random decoys hide how many groups you
are in. Group posts, files, seeds and governance are sent **only** to peers that proved membership.
Everything is also encrypted with the group key, so even a misbehaving peer couldn't read it.

**Reconnecting:** every peer you connect to over Tor is saved (its onion address only) and redialed
automatically after a restart or a dropped connection: right away, then after 2, 4, 8 … up to 30
minutes. *Peers → Saved peers* shows the status and lets you forget one.

Shortcuts: `Ctrl+T` new tab · `Ctrl+W` close tab · `Ctrl+L` address bar · `Alt+←/→` back/forward ·
`F5`/`Ctrl+R` reload · `Ctrl+Tab` next tab. Middle-click a sidebar entry to open it in a new tab.
Web links (`http(s)://`) are never loaded inside ZeroNode, since that would reveal your IP; they're
copied to the clipboard for Tor Browser instead.

- **Share:** toolbar → *📤 Share a file* (into the open private group, if one is open). The console reports which
  metadata was removed, and warns loudly for formats that can't be cleaned.
- **Fetch:** paste a content id into the address bar, or click *fetch* in the Content Index. If no connected peer has it, ZeroNode dials known
  seeders' onion addresses automatically.
- **Groups:** *＋ New group* / *🔑 Join group* / *🔗 Invite…* in the toolbar.
- **Backups:** *⋯ → Back up identity…* writes a password-encrypted copy of your identity.

### Tor-only, always

ZeroNode has no clearnet mode: every connection goes through Tor, and when Tor is down nothing is
sent. (An optional clearnet profile existed in earlier builds and was removed; `--allow-clearnet` now
exits with an explanation. Data an older build left in `~/.zeronode/clearnet/` is not touched; delete
it if you don't need it.)

### Networks that block Tor

`--tor-bridges obfs4` (or `snowflake`, `meek`) uses the bundle's built-in bridges;
`--tor-bridge "obfs4 …"` adds your own from bridges.torproject.org.

### Two instances on one machine (testing)

```bash
python3 zeronode.py --install-tor --tor-dir ./tor-bundle   # shared by both instances
ZERONODE_HOME=~/.zn-a python3 zeronode.py --port 45000 --no-update-check
ZERONODE_HOME=~/.zn-b python3 zeronode.py --port 45001 --no-update-check
```

Each instance runs its own Tor and gets its own onion address; connect B to A's bootstrap line.

### Web interface and home server

Any ZeroNode can be used from a browser: **Settings → 🖥 Web interface** (off by default,
always password-protected). *This computer only* serves `http://127.0.0.1:8765`; *home network* serves HTTPS with a
certificate ZeroNode makes itself (the browser warns once — compare the fingerprint shown in the settings).

**Always-on server (Debian 12/13, e.g. a Proxmox LXC container — no Docker):** unpack a release's
`zeronode-source.zip` in the container and run

```bash
sudo ./install-server.sh          # installs or updates: system user, Python venv, Tor, systemd service
sudo ./install-server.sh --web-setup   # change the web password / port / who can reach it
sudo ./install-server.sh --uninstall   # remove the program (your data in /var/lib/zeronode stays)
journalctl -u zeronode -f         # the log
```

The server is a full ZeroNode (`zeronode.py --server`): it holds sealed messages for friends, seeds your files, keeps
your websites and groups reachable — link it as one of your devices (Settings → Identity → 📱 Your devices) so it
acts as you. It installs signed updates by itself (2 of the 3 release keys) and restarts.

> ⚠ **Never make the web interface reachable from the internet** — no port forwarding, no DMZ, no reverse proxy to
> the outside. Away from home, use a VPN (WireGuard, Tailscale) or `ssh -L 8765:127.0.0.1:8765 you@server`.
> ZeroNode itself needs **no** open ports: it reaches everyone through Tor.

### CLI options

```text
--selftest / --skip-network        Run the headless self-test (skip the live-network check)
--port PORT                        Local (loopback) listener port behind the onion service (default 45000)
--connect ONION[:PORT]             Connect to this .onion peer once Tor is up
--bootstrap ONION[:PORT]           Dial this onion peer once Tor is up (repeatable; also bootstrap.txt)
--share PATH / --fetch CONTENT_ID  Share a file / fetch a content id on startup
--install-tor [--tor-dir PATH]     Download + verify the Tor bundle, then exit
--no-auto-tor                      Don't download Tor on first start or apply Tor updates by itself
--no-remember-peers                Don't save peers (no automatic reconnect after a restart)
--ui-smoke                         Open the window, drive every page/control offline, exit (testing)
--unlisted                         Ask peers not to pass your onion address on
--tor-source {auto,bundled,system} Which Tor to use (default: bundled, else a running system Tor)
--tor-bridges {obfs4,snowflake,meek} / --tor-bridge LINE   Bridges for censored networks
--no-tor                           Don't publish an onion service (client only)
--no-update-check                  Skip the release check (it only ever runs through Tor)
--make-package OUT.zip             Build a portable zip (app + verified Tor + licenses)
--release-keygen / --release-sign  Maintainer tools for signed releases (see below)
```

Environment: `ZERONODE_HOME`, `ZERONODE_PORT`, `ZERONODE_NO_AUTO_SETUP=1` (don't install Python
libraries by itself), `ZERONODE_NO_AUTO_TOR=1`, `ZERONODE_TOR_BUNDLE`, `ZERONODE_TOR_SOCKS_HOST/PORT`,
`ZERONODE_TOR_CONTROL_HOST/PORT`, `ZERONODE_TOR_CONTROL_PASSWORD` (environment only, never argv).

---

## Code layout

`zeronode.py` is the app; self-contained helpers live in `zeronode_parts/` (QR codes, translations, media
previews) and are imported by it. Start ZeroNode with `zeronode.py` as before.

## IP-leak protection

| Path | Behaviour |
|---|---|
| Network | Tor-only, always: one TCP listener on `127.0.0.1` (behind the onion service), no UDP, no LAN broadcasts, only `.onion` peers. Sends to anything else are refused in code. The only clearnet request is downloading Tor itself when it isn't bundled. |
| Tor connections | Valid v3 onions only, SOCKS5 with remote DNS, per-peer stream isolation, circuits rotated every 10 min, fail-closed if Tor is down. Parallel transfer lanes (`l1.<onion>`, `l2.<onion>`) each get their own isolated circuit. |
| Onion service | Lives only as long as ZeroNode's control connection (removed on exit/crash). Its local TCP listener is loopback-only, so IP scans can't link it to you. |
| Peer addresses | Only onion addresses are exchanged (signed, IP fields rejected); your onion address only goes to peers that reached you over Tor. |
| Hostnames / IPs | Refused — no system DNS lookups, no connections to IP addresses. |
| Updates | Release check and downloads only through Tor; Tor updates also come through Tor. |
| Embedded viewer | Never loads web pages (clearnet or onion); objects/forms/JS disabled; every page sanitized. Every resource request goes through ZeroNode's own handler, which serves only local meme thumbnails (`zn-img://<content id>`) and — while a ZeroNode site is open — that site's own files, and refuses everything else. |
| Websites you host | No web server, no listening port, no onion address of their own: files are served only as `site_get`/`site_data` messages over the existing end-to-end encrypted peer session, so nothing outside ZeroNode can reach them. Visibility (everyone on ZeroNode / friends only) is checked on every request and sites are listed only to people allowed to see them; "not shared with you" looks the same as "doesn't exist". Static files only; no traversal, symlinks or hidden files; per-peer rate limit; metadata scrubbed on publish. |
| Website apps (JavaScript) | Never run in ZeroNode's viewer. On request (per click, with a warning) a site is served to the local browser from 127.0.0.1 only, behind a random secret path, with `Content-Security-Policy: default-src 'self'; connect-src 'self'; form-action 'none'; object-src 'none' …`, no referrer and no DNS prefetch — the page can load only its own files, which still arrive over ZeroNode and are verified. |
| Site copies & versions | Each version is a manifest (path → size + SHA-256) signed with the owner's Ed25519 identity, announced by a signed head (version, manifest hash, visibility, state, "latest as of"). Copies are verified file by file; every node keeps the highest version seen per site and refuses lower ones (no rollback), and pages say when only an older version is reachable. Friends-only copies are kept only by friends and served only against an owner-signed, per-node access pass (3-day expiry). Switching to friends-only or deleting publishes a signed note that removes copies. |
| Websites you open | Only `zn://site/…` addresses, fetched from the host over ZeroNode (answers are accepted only from the host that was asked); scripts, frames, forms, plugins and refresh removed; images re-encoded; a page can load only its own site's files; links can't trigger ZeroNode actions or leave the network. |
| Offline delivery (mailbox) | Letters are sealed to the recipient's X25519 identity key (ephemeral ECDH + HKDF + ChaCha20-Poly1305), signed by the sender's Ed25519 key, padded to 512-byte blocks, and only accepted from friends. Holders learn sender, recipient and timing, never content; per-sender and size limits, 14-day expiry, deleted once the recipient confirms. |
| Profile at rest | Optional password: scrypt (N=2^15) → ChaCha20-Poly1305 for keys, onion key, friends, chats, groups (line by line), saved peers, mailbox, settings and shared-folder list; the file name is bound as associated data; a locked profile never falls back to a new identity. Emergency wipe overwrites, then deletes. |
| Stealth mode | The onion service is published with `ClientAuthV3` keys of your friends only (exchanged inside the encrypted session); everyone else can't even fetch its descriptor. |
| Robustness | `--fuzz N` throws N malformed messages (every message type × field name, hostile values) at a real node's handlers; the test suite runs 8000 on every change. |
| Decoy password | Every encrypted profile always has exactly one extra password slot (noise, or a decoy whose profile location is encrypted under the decoy password), so the files don't reveal whether a decoy exists. |
| Private chat & files | Sent over the existing end-to-end encrypted Tor session; accepted only from friends; files sent to a friend are served only to that friend, never listed or re-shared. Chat images are re-encoded to small PNGs before display (metadata dropped, decompression bombs refused). |
| Opening downloads | Programs/scripts are never opened. Other files: built-in safe preview (text, PNG, GIF), show in folder, or open externally after a warning. |
| Private groups | Group traffic only goes to peers that proved membership (session-bound proofs); everything is encrypted with the group key. |

**Residual risks:**
- Tor can't stop an adversary who watches both ends of a connection and correlates timing.
- A file you choose to open in an external app runs outside Tor.
- Metadata in Ogg/Opus, MKV/WebM, TIFF/RAW, GIF and SVG/HTML can't be removed safely; ZeroNode warns when you share them (use `exiftool -all=` or `mat2` first). Identifying *content* is never touched.
- `--connect` is trust-on-first-use; check the fingerprint on the peer's page.
- Keeping copies of sites you visit (on by default, switch on the Websites page) lets peers you're connected to
  see that you have them. Content someone already received can't be recalled; deletes and visibility changes
  only remove copies of nodes that hear about them.
- A website is published by your ZeroNode identity: visitors see which node hosts it (that's how they reach it),
  just like they see who sends them a file. Use a separate profile (`ZERONODE_HOME=…`) for a site you don't want
  tied to your usual identity.
- Without a password (Settings → Privacy & safety), data on disk is protected by file permissions only; with one,
  downloads and shared files are still stored unencrypted — use full-disk encryption too.
- Mailbox holders (your friends) see who leaves a message for whom and when — not the content.
- Voice messages and notifications use the operating system's audio/notification tools (no network).

---

## Architecture

Single process: a Tk main thread and an asyncio runtime on a background thread (`AsyncRuntime`).

- **Identity:** Ed25519 + X25519 keys (`0600`); node id = `BLAKE3("ZeroNode-ID:" + ed25519_pub)`.
- **Sessions** (`PeerSessionManager`): signed `hello`/`hello_ack` with ephemeral X25519 keys, bound to
  the time and the node they're for (`bound_nonce`), timestamp and nonce-replay checks; session key = HKDF(static DH ‖ ephemeral DH) for forward secrecy; `sealed`
  ChaCha20-Poly1305 messages with counter nonces and a replay window; encrypted keepalives (peers silent
  for 150 s are dropped with their keys); authenticated roaming so a session survives a reconnect.
- **Tor** (`EmbeddedTor`, `TorTransportManager`): bundled Tor launched with argv-only config, cookie
  auth, `TAKEOWNERSHIP`; a 30 s supervisor restarts Tor, re-publishes the onion service, rotates circuits,
  dials bootstrap/PEX peers and checks for Tor updates (through Tor). Onion dials are shared, retried with
  jitter and deadline-bounded.
- **Discovery** (`ContentDiscovery`, `PeerDirectory`, `KnownPeers`): signed PEX (swarm) and seed
  announcements bound to the signer's node id, lifetime- and size-capped, per-source budgets; saved
  peers reconnected with backoff; group traffic gated by session-bound membership proofs.
- **Transfers** (`TransferManager`): random piece order, adaptive AIMD window (4–64), multi-source,
  parallel Tor lanes; for files of 64+ chunks the leaf-hash list is fetched once and root-verified so
  chunks travel without per-chunk proofs; every chunk is bound to its index; partial downloads keep a
  bitfield on disk and resume (damaged chunks on disk are detected and refetched).
- **Scrubbing** (`scrub_file_bytes`): JPEG, PNG, HEIC/AVIF (Exif/XMP items), MP4/MOV/M4A/3GP
  (metadata boxes incl. GPS, timestamps — in place), MP3 (ID3v1/v2, APE), FLAC (all but stream info/
  seek table), WAV/AVI/WebP (metadata chunks), ZIP family incl. DOCX/XLSX/PPTX/ODF/EPUB (authors, edit
  ids, dates, home paths, embedded images), PDF (info dictionary, XMP, compressed object streams —
  in place, length-preserving).
- **Groups:** encrypted posts, chat/forum, signed governance (roles, bans, secret rotation — automatic after
  every kick or ban), ratio policies.
- **GUI:** dark Tk shell with an embedded (sanitized, network-disabled) HTML view.

---

## Releases & updates

**For users:** ZeroNode checks this repository's latest GitHub release **through Tor** at start and then once a
day, and asks before installing anything. Every update must be signed with the release key pinned in
`zeronode.py` (`RELEASE_SIGNING_PUBKEY`) and be newer than the running version — otherwise it's refused.
- *AppImage / Windows `.exe`:* the new app is streamed to disk through Tor, its signature checked, and it replaces
  the app file (the `.exe` is renamed to `.old` first, because Windows can't overwrite a running program). Restart
  now or next time. If the app's folder isn't writable, ZeroNode shows the download link instead.
- *Running from source:* `zeronode-source.zip` (zeronode.py + zeronode_parts/ + docs) is checked file by file and
  installed; the previous version is kept in `.zeronode-backup/`.

**Release keys — 2 of 3.** An update is installed only when **two** of the three keys pinned in `zeronode.py`
(`RELEASE_SIGNING_PUBKEYS`) signed it: a key on your computer, one in GitHub Actions, and one on paper. A stolen
key alone can't publish an update; a lost key doesn't stop you.

**For the maintainer — once:**

```bash
python packaging/release.py --setup        # makes the three keys, writes the public keys into zeronode.py
#  - laptop key: ~/zeronode-release.pem (password-protected) — back it up
#  - CI key:     add it on GitHub → Settings → Secrets and variables → Actions → New repository secret,
#                name ZERONODE_RELEASE_KEY
#  - paper key:  write it down, keep the paper safe (never store it on a computer)
git commit -am "Release keys" && git push
sudo dnf install gh && gh auth login       # the release script uses the GitHub CLI
```

**Each release:**

```bash
# 1. set the version (+ a CHANGELOG.md entry to fill in), commit
python packaging/release.py --bump 8.0.1          # add --critical for a required update (see below)
git commit -am "Version 8.0.1" && git push
git tag v8.0.1 && git push origin v8.0.1
# 2. GitHub Actions builds + tests the .exe and AppImage, makes zeronode-source.zip, signs everything with the
#    CI key and attaches it all to the release (1 of 2 signatures). When that run is green:
python packaging/release.py --key ~/zeronode-release.pem --release v8.0.1
# 3. checks the source package on GitHub contains exactly your code, adds your signature (2 of 2), uploads it
```

Until step 3, a release has only one signature, so nobody is offered it — pushing the tag first is safe.

**How fast it spreads.** Every ZeroNode checks at start and about every 6 hours. Peers also tell each other their
version when they connect, and a node that sees a peer with a newer version checks right away (at most every 30
minutes) — so once a few people have updated, the rest are offered it within minutes of connecting to them.

**Required (critical) updates.** `--bump X --critical` also sets `NETWORK_MIN_VERSION = X`. Nodes running that
release stop using data from older clients and send them "update required"; an older client (8.0.3 or newer)
that hears this checks GitHub at once and installs the signed release **without asking**, then offers the
restart. The message itself proves nothing — it only makes the client check; what gets installed must still be
signed by 2 of the 3 keys, so a fake "update required" changes nothing. Use it only for fixes the network
really needs: older clients are cut off from updated ones until they update. (Clients from before this feature
— 8.0.2 and older — don't understand the message; they're still cut off and update at their next check.)

**A key is lost or stolen:** replace just that one — the other two keep working:

```bash
python packaging/release.py --rotate laptop     # or: ci, paper
# commit, then release as usual signed by the two OTHER keys (laptop lost: --paper instead of --key)
```

Installed apps trust the new key once they have that release, and the old key becomes worthless.

### App builds (`.exe` / AppImage)

Built with PyInstaller by `packaging/build.py`. Both can be built **on Linux**; the `.exe` is built
through Wine with the official Windows Python:

```bash
python3 -m venv .venv-build && . .venv-build/bin/activate
pip install -r requirements.txt -r packaging/requirements-build.txt   # PyInstaller pinned
python packaging/build.py --with-tor --test              # -> dist/ZeroNode-x86_64.AppImage (+ .tar.gz)
python packaging/build.py --windows --with-tor --test    # -> dist/ZeroNode-windows-x86_64.exe  (needs Wine)
python packaging/build.py --all --with-tor --test        # both
```

- `--windows` needs Wine (`sudo dnf install wine`). The script creates its **own** Wine prefix in
  `build/wine` (your `~/.wine` is untouched) and installs the official Windows Python 3.13.17 there
  (SHA-256 pinned, matching python.org's published value). The first run takes a few minutes; later
  runs reuse it. The `.exe` is tested under Wine; still try it on real Windows before a release.
- On Windows itself: `python packaging\build.py --with-tor --test` builds the `.exe` natively.
- `--with-tor` downloads the official Tor Expert Bundle, verifies its signature against the pinned
  Tor Project key and bundles it **with its licenses**, so the app needs no download on first start.
- `--test` runs the built app's self-test and, when a display is available, `--ui-smoke` (opens the
  window and clicks through every page, tab and address-bar action).
- The AppImage uses `appimagetool` 1.9.1, pinned by SHA-256. Build the Linux app on an older distro
  (CI uses Ubuntu 22.04) so it runs on more systems; it needs a Python with Tk.
- **CI does it all:** *Actions → build → Run workflow* gives both files as downloads; pushing a tag
  like `v8.0.0` also attaches them to a GitHub release.

Differences from the `.py` version:
- **Tor updates** go to `~/.zeronode/tor-bundle`, since the app itself is read-only. The newest Tor
  wins automatically.
- **App updates** install themselves (signed, through Tor) — see [Releases & updates](#releases--updates).
- **Output:** the Windows app has no console, so it writes `~/.zeronode/zeronode.log`.
- **Not code-signed:** Windows SmartScreen warns on first start. Signing needs a paid certificate.

**Portable zip** (needs Python on the target machine): `python3 zeronode.py --make-package ZeroNode.zip`
after `--install-tor --tor-dir ./tor-bundle`.

### Bundled Tor & licensing

- Tor is 3-clause BSD; redistributing it requires its copyright notice and license, which are in the
  bundle's `docs/` (also OpenSSL/Apache-2.0, libevent/BSD, lyrebird, conjure). The installer and
  `--make-package` always include `docs/`; keep it in every package.
- Don't imply Tor Project endorsement or use "Tor"/the onion logo in the product name; "uses Tor" is fine.
- None of these licenses is copyleft, so they put no conditions on ZeroNode's own license.
- Using Tor is legal in most countries but restricted or blocked in some (e.g. China, Iran, Russia,
  Belarus, Turkmenistan); bridges help with blocking, not with the law.
- Tor is public open-source encryption software; for commercial distribution, check export rules with
  a lawyer. This is not legal advice.

---

## Data layout (`~/.zeronode` or `$ZERONODE_HOME`)

- `profile.json` — data-layout version (drives the automatic upgrade)
- `python-env/` — private Python libraries installed on first start (safe to delete; rebuilt)
- `identity_ed25519.pem`, `identity_x25519.pem` — your identity (`0600`); a damaged key file is kept
  as `*.broken-<time>` and replaced instead of crashing
- `onion_key` — your onion service key (`0600`)
- `bootstrap.txt` — onion bootstrap peers you added (`0600`)
- `sites/<name>/` — your websites: `www/` (published files), `site.json` (name, who can see it) and the signed `manifest.json` (`0600`)
- `site-copies/` — verified copies of others' sites you help keep online, newest signed versions seen, access passes
- `known_peers.json` — saved peers (onion addresses only) for automatic reconnect (`0600`)
- `friends.json`, `dms/<node id>.jsonl` — friends, requests and private chat history (`0600`)
- `thumbs/` — re-encoded PNG previews of chat images/memes (`0600`)
- `groups/` — group records, encrypted logs, ratio ledger
- `downloads/` — finished files; `*.part` + `*.part.state` for resumable downloads
- `staging/` — scrubbed copies of files you share
- `tor-bundle/` — verified Tor Expert Bundle (+ `ZERONODE_BUNDLE.json`); `tor-data/` — Tor state (`0700`)
- `retired-identity-<date>/` — an old, possibly IP-linked identity moved aside by the upgrade (kept, not used)
- `clearnet/` — only if an earlier build created it; no longer used (safe to delete)
- `updates/` — downloaded updates

Two running instances must not share a `ZERONODE_HOME`.

### Upgrading from an older version

Just start the new version; nothing to do by hand. Older ZeroNode versions ran without Tor-only mode,
so their node id and onion address may have been seen together with your IP. On the first start the
upgrade, which runs once and deletes nothing:

- moves the old `identity_*.pem` and `onion_key` aside into `retired-identity-<date>/` (kept, not
  used), together with a copy of your groups;
- gives you a **fresh identity** that can't be linked to the old one;
- keeps your groups, downloads and shared files where they were. Groups you created keep their owner
  rights under the old identity, so transfer ownership from an old install if you need it;
- leaves a `clearnet/` folder from a clearnet-era build untouched and tells you once;
- shows what it did in the console.

---

## Testing

```bash
python3 zeronode.py --selftest          # 165 checks (add --skip-network to skip the live Tor/GitHub check)
python3 -m pytest -q tests              # self-test + live test, via pytest
python3 zeronode.py --live-test         # 3 real nodes, every feature end-to-end (loopback, ~20 s)
python3 zeronode.py --live-test --tor   # the same through real Tor (each node runs its own Tor; ~5–10 min)
```

The **live test** starts three real ZeroNode processes (A, B, C) with separate profiles and drives
them like users: connect, version exchange, friend request → receipt → accept, private chat both
ways with ✓✓ receipts, memes (auto-download + preview), private files (a non-friend can't fetch
them), public sharing with metadata removal, private groups joined after connecting (membership,
chat both ways, rule change, group files), offline delivery, restarts on either side, and
simultaneous connects. Each node runs the app's real core without the window
(`--headless-node`), so the code paths are the ones the buttons use.

```bash
xvfb-run -a python3 zeronode.py --ui-smoke   # opens the real window and drives it (any display works)
```

CI: `.github/workflows/selftest.yml` runs the self-test on Linux, macOS and Windows, plus the UI smoke
test on Linux (virtual display) and Windows; `.github/workflows/build.yml` builds and tests the apps.

---

## Design decisions (not gaps)

- **Tor-only, no clearnet mode:** a clearnet fallback would need relays or direct connections, and
  both expose your IP. Networks that block Tor are handled by Tor's own bridges (`--tor-bridges`).
- **No NAT traversal / hole punching:** onion services work behind any NAT; hole punching would add an
  IP-revealing path.
- **No rarest-first piece selection:** peers seed complete files only, so every source has every
  piece; random order spreads load and hides file structure.
- **No QUIC/mDNS/LAN discovery:** Tor streams carry everything; announcing yourself on the local
  network would identify you to it.

## Repository

- `zeronode.py` — the application
- `start-zeronode.sh`, `ZeroNode.command`, `ZeroNode.bat` — launchers (Linux, macOS, Windows)
- `docs/USER_GUIDE.md` — the user guide (bundled into the apps)
- `packaging/build.py`, `packaging/requirements-build.txt` — `.exe` / AppImage builds
- `zeronode_parts/` — helper modules (QR codes, translations, media previews)
- `packaging/release.py` — signed source releases for the updater
- `README.md`, `requirements.txt`, `CHANGELOG.md`
- `LICENSE` (GPL v3), `THIRD_PARTY_NOTICES.md`, `docs/LEGAL.md`, `SECURITY.md`
- `tests/`, `.github/workflows/selftest.yml`, `.github/workflows/build.yml`
- `tor-bundle/`, `build/`, `dist/` — not in git

## Third-party content

- Emoji images for the picker: [Twemoji](https://github.com/jdecked/twemoji) 15.1 (graphics © Twitter,
  Inc. and other contributors), licensed CC-BY 4.0, resized to 22 px and embedded in `zeronode.py`.
- Tor (bundled in app builds): see "Bundled Tor & licensing" above.

## License

Copyright © 2026 The ZeroNode authors.

ZeroNode is free software: you can redistribute it and/or modify it under the terms of the **GNU General Public
License** as published by the Free Software Foundation, either **version 3** of the License, or (at your option)
any later version. ZeroNode is distributed in the hope that it will be useful, but **WITHOUT ANY WARRANTY**;
without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See [`LICENSE`](LICENSE).

Third-party components and their licenses: [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). Terms of use and
privacy: [`docs/LEGAL.md`](docs/LEGAL.md). Security reports: [`SECURITY.md`](SECURITY.md).
