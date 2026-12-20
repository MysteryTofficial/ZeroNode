# Changelog

## 8.2.0-alpha

- **New interface (step 1 of the redesign):** the desktop app now opens in a modern window — the same interface as
  the web interface (Windows: Edge WebView2; Linux: the system's GTK + WebKitGTK). New sidebar with icons (collapses
  to an icon rail), search bar (Ctrl+K), a **live traffic meter** (click it for the 10-minute graph and where the
  traffic goes) and a status pill. Dark, light and high-contrast colours; full keyboard use with visible focus.
  System file dialogs in the window. Settings → Appearance → Window (or `--classic`) brings back the old window;
  without a web view it's used automatically.
- **New look for every page (step 2):** modern pages in the new window and the web interface (the classic window keeps
  its style); **Simple / Advanced** switch at the top — plain words by default, technical facts (keys, ids, Tor
  circuits, content ids) one click away or shown in place; dark, light and high-contrast themes.
- **Home** rebuilt: connection status, traffic today and where it goes, quick actions, recent chats next to downloads.
- **Files manager:** tabs (I'm sharing · Downloads & uploads · Shared with me), who can get each file (everyone or a
  group), what's being sent right now, how much went out.
- **Everything works in the web interface now:** new websites from a template and a page editor, blog posts, invite
  tickets, backup with friends, who-can-see-it, handing a group over, safe previews, stickers and an emoji picker.
- **Websites open in the new interface** (and the web interface): pages, pictures, styles, links between pages and
  guestbooks — shown safely (no scripts; links can't leave the site's own files).
- **Chats like the design:** your private conversations in a list next to the chat (find, All · Online · Unread,
  last message, unread count, **＋ Friend**) and an **ⓘ Details** panel on the right: who it is, verification, mute,
  media, export, disappearing messages, members and roles, links.
- **Groups are their own place:** each group is listed on the left (no longer inside Chats); opening one shows its
  channels next to it — Talk (# chat) · Plan (notes, tasks, forum) · Files · Admins only (admin panel) — and
  **＋ New or join a group** sits under them.
- **Files:** filter chips (Everyone · In groups · Photos · Videos · Audio · Documents) and a filter box; tick files for
  **copy links / stop sharing** in one go; click a file for its details (who can get it, what's being sent, actions).
- **Tidier sidebar tree:** Chats, Settings and group channels no longer repeat their column in the tree; **📌 Pinned** chats (pin one
  from its ⓘ Details) sit above the groups; Files shows how many transfers are running, People how many are connected.
- **🛡 Admin panel for groups** (owner and admins): members with make admin / demote / remove / ban / hand over, join
  requests, invites, bans and group settings in one place.
- **Settings reorganized** with their own column: You & your devices · Privacy & safety · 🔔 Notifications ·
  📂 Files & downloads · Layout & look · 🖥 Web interface · Network & Tor · Updates · Connection doctor · Data usage.
- **Customize (step 3):** Settings → Layout & look — **ready-made looks** (ZeroNode, Midnight, Daylight, Forest,
  Power user, Easy to read, High contrast), **accent colour**, **font** (system, Inter, easy to read), messages as
  **lines or bubbles**, **comfortable or compact** spacing, a **"like my computer"** theme, how the ⓘ Details panel
  opens, the **start page** (Home, Chats, Files or where you left off), the **sidebar's order** and which entries it
  shows, a live preview and **reset to the default layout**. Changes show at once in the window and the web interface.
- **Channels in groups (step 4):** more chats in one group — **#general** (the group's chat so far) plus channels
  like #trip-planning, each with a topic; a channel can be **"only owner & admins write"** (announcements). The owner
  and admins make, edit and remove them (＋ next to *Talk* in the group's column, or the admin panel); like other
  admin actions they're signed, so every member's ZeroNode checks them. Polls, events and files go into the channel
  that's open. Older versions still work: they show all channels' messages in one chat.
- **Roles and rights (step 5):** the owner and admins make **custom roles** (name, colour, order) and choose what
  each may do — send messages, share files, react, polls and events, @everyone, ignore slow mode, manage channels,
  the timer and who can write, remove messages, remove members, ban, manage roles — and what **everyone** may do.
  People with "Manage roles" only change roles below their own, with rights they have themselves. Channels can be
  limited to **some roles**. Every change is signed and checked by every member's ZeroNode; a message counts with
  the rights its author had when it was sent. The admin panel shows each person only what they may do, and members
  with a moderating role can open it too. Role colours show on names in the chat.
- **Link previews (step 6):** links in chats are clickable and get a card — zn:// websites (site name, page title and
  description, fetched inside the network and checked against the site's signed manifest), contact links and group
  invites. **Web links (https://) have no preview by default**: a 🧅 *Preview through Tor* button makes one, and
  Settings → Privacy & safety → *Web link previews* makes them automatically. They're always fetched through Tor on
  a circuit of their own, text only (title, description, site name; no pictures, no scripts), at most 256 KB, and
  kept in memory only. Clicking a web link still only copies it.
- **Send later and reminders (step 7):** ⏱ next to Send schedules a message (in 1 hour, in 3 hours, tonight, tomorrow
  morning, Monday, or a date and time you pick) — it waits in the chat with *send now · edit · cancel* and this
  ZeroNode sends it then (as soon as it runs again if it was off; a home server sends it even when your computer is
  off). **⏰ remind me** on any message rings at the time you choose and lands in 🔔 Mentions, which also lists
  what's coming up.
- Fix: event reminders (15 minutes before a group event) now also work in the new window and on a home server —
  before, only the classic window ran them.
- **Media player (step 8):** ▶ play videos and music inside ZeroNode — from chats, Files and a file's details — with
  the codecs your system already has (MP4/H.264, WebM, MP3, FLAC, Ogg, Opus, WAV, AAC); you can jump anywhere.
  Other files: *Open in my player*. **👥 Watch together** with a group or a friend: they get an invite (with the
  file, if they don't have it yet) and press *Join*; play, pause and jumps are shared live with whoever is watching —
  sent straight to the people online, never stored in the chat.
- **Drop links (step 9):** send a file to someone **without ZeroNode** — they open a link in Tor Browser and download
  it straight from your computer (no upload anywhere). Each link gets an **onion address of its own**, so it never
  reveals your ZeroNode address (and works in stealth mode). Choose how long it works (1 hour / 1 day / 7 days), how
  many downloads (1 / 5 / unlimited), an optional password, and whether they may **send files back** (up to 2 GB,
  saved in Downloads → "From drop links"). **📥 Ask someone for a file** makes a link that only receives. Their page
  has no scripts and loads nothing from elsewhere. Manage links in Files → Drop links; they survive a restart until
  they expire (ZeroNode has to be running for them to work).
- **Personal cloud (step 10):** Files → ☁ Personal cloud — folders that stay the same on all your **linked devices**
  (computers, your home server), like your own Dropbox without a company in between: end-to-end encrypted, over Tor,
  only your own devices. Add a folder and it appears on your other devices by itself (in "ZeroNode Cloud" in your
  home folder); new files, changes and deletions follow, through whichever devices are online. Safety net: a file
  replaced by a newer version is kept as an **old version for 30 days**, deleted files stay in the **sync bin** for 30
  days, and a file changed on two devices keeps both versions (*Keep both* / *Use this version*).
- **On your phone (step 11):** the web interface works like an app on a phone — bottom tabs (Home · Chats · Files ·
  More, with the unread count), the chat list, a group's channels and Settings full screen first, then the chat or
  page with **← back**; it fits around the notch and the home bar. **Install ZeroNode on this phone** puts it on the
  home screen (Android: the browser's install prompt; iPhone: Share → Add to Home Screen). Nothing is stored on the
  phone — when your ZeroNode can't be reached (away from home, VPN off) it says so.
- Fix (new window on Linux and Windows): the system's file dialog now opens — the window asked for it through
  pywebview's script bridge, which the window's security policy blocks (it builds functions from text); ZeroNode now
  opens the dialog itself. That also removes the "Interface error: EvalError" and "window.native…" messages, and on
  Linux the window starts with GTK directly instead of trying Qt first (no more Qt traceback when PyQt is installed
  without WebEngine).
- Group changes made while nobody is connected are reported calmly ("members get it when they're next online")
  instead of as an error — they're kept and passed on.
- Fix: two lines needed Python 3.12 — the server on Debian 12 (Python 3.11) would not have started. CI now checks
  for Python 3.10 compatibility.

## 8.1.0-alpha

- **🌐 Web interface:** use ZeroNode from a browser — on the same computer or (HTTPS) from your home network; off by
  default, password-protected. Never forward its port to the internet.
- **Home server:** `install-server.sh` installs ZeroNode on Debian (e.g. a Proxmox LXC) as an always-on systemd
  service with the web interface — no Docker; it installs signed updates by itself.
- **📂 Downloads folder** can be chosen (Settings → Network).
- **📱 Linked devices:** use ZeroNode on several computers as one person — friends, private chats, groups, bookmarks
  and muted chats are shared; friends see one contact. Each computer keeps its own keys (signed both ways).
- **Offline delivery in groups:** a post made while no other member is online is sealed for members and left with
  friends, like private messages.
- **📝 Group notes and ✅ task board**, and **📅 event reminders** (15 minutes before and at the start).
- **🖼 Media gallery**, **💾 chat export** (HTML or text) and **🔕 mute** for every chat.
- **🔊 Notification sounds** and **🌙 quiet hours**.
- **Drag and drop** files onto the window (into the open chat, a group, or to share them).
- Updates spread faster: checked every 6 hours and right away when a peer runs a newer version; critical releases
  (`release.py --bump X --critical`) make older clients update.

## 8.0.2-alpha

- First automatic update (no other changes).

## 8.0.1-alpha

- Fix: the Linux app couldn't make HTTPS connections on distributions other than Ubuntu (e.g. Fedora), so it
  couldn't check for updates. **8.0.0-alpha can't update itself — please download this version once by hand.**
  From this version on, updates install themselves (signed by 2 of the 3 release keys, downloaded through Tor).
- The update check works even when GitHub's API limit is reached (common over Tor), and nobody is offered a
  release before it is fully signed.
- Windows build: Tor's signature is checked with ZeroNode's built-in checker (Git's gpg failed there).

## 8.0.0-alpha — first public release

- Tor-only private messenger, file sharing, private groups (chat, forum, files, roles, bans, key rotation,
  limited invite links, announcement and slow mode), websites that exist only inside ZeroNode (from a folder,
  a blog, or the built-in page editor with templates), ZeroNode search, mailbox delivery through friends.
- Files of any size (streamed hashing), sharing queue with progress, sharing and seeding continue after a
  restart, waiting list for downloads, per-download pause/priority, watch while downloading, seeding limits.
- @mentions and a replies inbox, backups kept by friends, local problem reports, data usage, connection doctor.
- Signed updates for the source version (`zeronode-source.zip` + signature), app builds for Windows and Linux.
- Licensed under the GNU GPL v3.0 or later.
