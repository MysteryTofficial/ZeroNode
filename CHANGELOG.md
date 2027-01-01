# Changelog

## 8.3.1-alpha

- Fix: after a connection broke, one side could go on sending into a session the other had already forgotten, so
  messages didn't arrive for minutes although the friend looked connected. Both sides now renew their keys by
  themselves, and unconfirmed messages are sent again.
- Fix: a computer you unlinked stops counting as its former owner for friends at once, also when the owner's other
  computer hasn't told them yet.
- Fix (Windows): of two group posts made within the same 16 ms, the second was lost.
- 8.3.0-alpha was never released (its Windows build failed the self-test); everything listed there is in this version.

## 8.3.0-alpha

- **Security — a removed group member can't come back with a new identity:** kick and ban now change the group's key by
  themselves. Before, only the old identity was refused, and with the key they still had, a fresh one was let in. Known
  members get the new key automatically (also if they were offline); invite links and limited invite links made
  before stop working, so share a new one. If an admin removes someone, the owner's ZeroNode changes the key as soon as
  it hears of it; until then (at most 7 days) nobody unknown is let in. **If you removed someone with an older
  version, press 🔑 Rotate secret once.** Groups without an owner can't change their key.
- **Security — handshakes can't be replayed:** the signature now also covers the time and whom the handshake is for.
  Before, someone you had once connected to could sign in to others in your name later: they couldn't read anything,
  but made you look online and drew your messages to themselves until the keys were renewed. Versions up to 8.2.0
  can still connect; their own handshakes stay replayable until they update.
- **Security — web interface:** many passwords sent at the same moment no longer slip past the limit of 5 wrong tries.
- Fix: messages for offline group members weren't left with friends after a restart, until you had met the member again
  (their encryption key wasn't saved).
- Fix: after unlinking two devices, friends could go on accepting the other device as you — when it was unlinked there
  and not here, they never heard of it.
- Fix: a malformed device list from a peer caused an internal error (only the connection to that peer was closed).
- **GIFs play in every chat:** friend chats, groups and channels now show GIFs (and animated WebP) moving in the new
  window and the web interface — an animated preview, re-encoded like every picture preview (no hidden metadata,
  small). GIFs already in your chats get theirs in the background. Animated stickers stay animated too. (The classic
  window still shows the first frame.)
- **🎞 GIF button:** shows the GIFs from your chats (sent, received, picked before) — search them by name and send
  one again with a click; nothing to set up, nothing leaves the computer. **Optional KLIPY search** for whoever
  wants more: turn it on with your own free key (Settings → Privacy & safety → 🎞 GIFs). It goes through Tor on a
  circuit of its own; the window itself never talks to KLIPY, and the GIF you pick is sent like any picture (friends
  never contact KLIPY).
- **🎤 Voice messages in the new window, the web interface and on the phone:** click 🎤, talk, click ⏹ — recorded in
  the page as the same 16 kHz WAV as the classic window (everyone can play it), and played right in the chat. The
  Linux window may now use the microphone (only ZeroNode's own page, never the camera); a window that can't falls back
  to the app's own recorder. Only the interface may ask for the microphone — pages and websites never can.
- **👤 Profiles in the sidebar:** see which profile you're in and switch, or make a new one (Work, Personal, …), from
  the bottom of the sidebar. Switching now works in the new window too, and restarts cleanly in the AppImage and the
  Windows app. Another device's browser can't switch your profile.
- **💾 Export a chat with its files:** a .zip with a readable page (pictures shown, voice and audio playable, every file
  linked), a group's channels as sections, polls and events kept. Also works from the web interface (it downloads).
- **🏷 New sticker panel:** Recent first, a tab per pack, search by name, one click sends; animated stickers move.
  **Settings → 🏷 Stickers** is a sticker manager: rename stickers, reorder them, move them between packs, delete them;
  make, rename, reorder and delete packs. New stickers are named after their file. "Save as sticker" on a GIF now
  keeps it animated.
- **🗑 Delete a profile** (Settings → You & your devices → Profiles): type its name to confirm; its private files
  are overwritten first, then the whole profile goes. Not the one you're using (switch first), not the main profile,
  not one that's open in another ZeroNode window — and only on the computer itself, never from another device.
- **Chat bubbles are the default** message style in the new window and the web interface. Profiles still on
  "lines" switch once (not when you'd picked a ready-made "lines" look); Layout & look switches back any time.
- **⚙ Settings → 🎞 GIFs**, a GIF manager like the sticker one: ⭐ favourites (first in the GIF panel, in your
  order), rename GIFs so the panel's search finds them, hide a GIF from the panel (the chat keeps it), add your own
  GIFs and delete those. KLIPY's settings moved here too; the GIF panel has a **Manage…** button.
- **🖼 Pictures and GIFs open big:** click one in a chat, channel, the media page or the details panel. Zoom with the
  mouse wheel (where the pointer is), a pinch, + / − or a double click/tap; drag to move around; ← → or a swipe for the
  other pictures on the page; Esc or a click beside it closes. The preview shows at once, then a sharper version
  (re-encoded — no hidden metadata — phone photos the right way up, GIFs still animated).
- **Groups open where you left off:** clicking a group in the sidebar opens the channel you were in last there (kept
  across restarts). "About this group" is still at the top of the group's column; a channel that was removed meanwhile
  falls back to the group's page. (On a phone a group still shows its list of channels first.)
- Fix (new window on Linux): a chat or channel sometimes went blank until you scrolled. Every update reloaded the
  whole page, and WebKitGTK sometimes didn't draw a page that was just reloaded and scrolled. Updates (new messages,
  typing, sending) now change the page in place — no reload, your scroll position kept, at the newest message when
  you were there — and a full load gets a nudge that makes it draw. A playing voice message or video is no longer cut
  off by an update.
- Fix: **open** and **show in folder** did nothing (Linux and Windows). In the Linux app the system's opener and the
  file manager inherited the app's own library paths and crashed at start; on Windows the new window's clicks ran on
  a thread where the shell's "open" quietly does nothing. Now the opener starts cleanly, and if nothing could open a
  file ZeroNode says why and where the file is instead of staying silent.
- Fix: **show in folder** still did nothing. On Windows, Explorer ignored the request for paths with spaces (it needs
  `/select,"path"`). On Linux, the file manager asked over D-Bus often opened *behind* the window on Wayland; now your
  default file manager (Dolphin, Files, Nemo, Caja) is started directly with the file selected, so it comes to the
  front — D-Bus and then simply opening the folder are the fallbacks. The activity log says which way was used.
- Fix: clicking a group invite in a chat (private or group) said "Unknown private group join… (join it first)" instead
  of joining. Now it asks once, joins and opens the group (already in it: it just opens it).
- Fix: a voice message recorded in the classic window always went to #general, even when another channel was open.
- Fix: a deleted website (or a listed group you left) stayed in ZeroNode search — yours and your peers' — for up
  to 45 days. It now leaves your search at once and peers get a signed "no longer listed" the next time you're
  connected. Sites their owner deleted are hidden from results too. Already-deleted ones are cleaned up on the next
  start.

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
