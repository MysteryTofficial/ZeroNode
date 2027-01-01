# ZeroNode User Guide

ZeroNode lets you share files and talk in private groups directly with other people — no server,
no account. Everything travels through **Tor**, so the people you connect with only ever see your
**onion address** (a long name ending in `.onion`), never your IP address or location.

The window works like a small web browser: tabs, back/forward, and an address bar.

---

## 1. Starting ZeroNode

| System  | How to start |
|---------|--------------|
| Windows | Double-click **ZeroNode-windows-x86_64.exe** |
| Linux   | Make **ZeroNode-x86_64.AppImage** executable once (right-click → Properties → *Allow executing*, or `chmod +x ZeroNode-x86_64.AppImage`), then double-click it |
| From source | `./start-zeronode.sh` (Linux), `ZeroNode.command` (macOS), `ZeroNode.bat` (Windows) |

**ZeroNode keeps running in the background.** Closing the window doesn't quit it — messages, file transfers,
your websites and the sites you keep copies of keep working, and you get a notification for new messages.
On **Windows** it goes to the **tray icon** next to the clock (click it to open the window; its menu also has
**Lock** and **Quit ZeroNode**). On **Linux and macOS** the window is minimized to the taskbar/dock — the same on
every desktop (KDE, GNOME, Xfce …) — so click it there. Starting ZeroNode again also brings the running window
back. To quit: **⋯ → Quit ZeroNode**.
Prefer the old behaviour? Settings → Layout & look → 🗕 Keep running in the background → off.

**The first start** takes a minute or two: ZeroNode starts its own private Tor and connects to the Tor
network. Watch the line at the bottom of the window — when it says **Tor onion service active**, you're
online. (If your copy didn't come with Tor built in, ZeroNode downloads the official Tor first and checks
its signature. Your network can see that Tor was downloaded; nothing else.)

Windows may show *"Windows protected your PC"* for apps that aren't from the Microsoft Store: click
**More info → Run anyway**.

---

## 2. The window

**New interface.** ZeroNode opens in a modern window: the sidebar on the left (☰ makes it a narrow icon bar), the
search bar at the top (**Ctrl+K**), the **traffic meter** (↓ download / ↑ upload — click it for a 10-minute graph
and what the traffic is for), and the status pill (green = connected privately through Tor; click it for the
connection doctor). **⏻** quits ZeroNode. It needs the web view of your system:

- **Windows 10/11:** built in (Edge WebView2).
- **Linux:** GTK + WebKitGTK with Python bindings — already there on most desktops. If ZeroNode opens the classic
  window instead: Fedora `sudo dnf install python3-gobject webkit2gtk4.1` · Debian/Ubuntu
  `sudo apt install python3-gi gir1.2-webkit2-4.1`.

- **Chats:** your private conversations in a list next to the open chat (find, All · Online · Unread, **＋ Friend**).
  **ⓘ Details** at the top opens a side panel: mute, media, export, disappearing messages, members and roles.
- **Groups:** each group has its own entry on the left. Open it and its channels appear next to it: **# general**
  and the group's other channels, notes, tasks, forum, shared files and — for the owner and admins — the
  **🛡 Admin panel**. **＋ New or join a group** is under the list of groups.
- **Channels:** the owner and admins add one with **＋** next to *Talk* (name, what it's for, and whether everyone or
  only owner & admins write there); ✏ edit and 🗑 remove are at the top of the channel. Messages, polls, events and
  files go into the channel that's open. Members with an older ZeroNode see all channels in one chat.
- **Roles:** in the 🛡 Admin panel → *Roles and rights*, **＋ New role** (for example "Trail leaders"), then switch
  its rights on and off (Talking · Organising · Moderating) and give it to members (*role…* next to a member, or
  *Give this role to someone*). *everyone* sets what every member may do. A channel can let only some roles write.
  Everyone in a group can read every channel — they all hold the group's key; for a private room, make a separate
  group.
- **Files:** filter with the chips or the box; tick files to copy their links or stop sharing them together; click a
  file's name for its details.
- **Settings** has its own column with every section. In Chats and Settings the sidebar is a narrow icon bar; ☰ shows
  the whole tree again.
- **Sidebar tree:** Chats, Settings and a group's channels aren't repeated in it (they have their column).
  **📌 Pin to the sidebar** in a friend's ⓘ Details puts that chat under *Pinned*.
- **Websites** open right inside the window (without scripts, like everywhere in ZeroNode).
- **Send later:** type a message and press **⏱** next to Send — pick a time (in 1 hour, tonight, tomorrow morning, …
  or your own). It waits in the chat (*send now · edit · cancel*) and this ZeroNode sends it then; if it isn't
  running at that moment, as soon as it runs again. On a home server it's sent even when your computer is off.
- **Remind me:** *⏰ remind me* under a message — at that time you get a notification and it shows in 🔔 Mentions
  (which also lists what's coming up).
- **Play videos and music:** *▶ play* on a video or song (in a chat, in Files, or in a file's details) opens the
  built-in player — formats your system can play (MP4, WebM, MP3, FLAC, Ogg, Opus, WAV, AAC); anything else:
  *Open in my player*. **👥 Watch together…** above the player invites a group or a friend (the file goes along if
  they don't have it); they open it and press **Join**, and play, pause and jumps are shared while you watch.
- **Drop links (people without ZeroNode):** *🔗 drop link* on a file (or Files → Drop links → *Send a file to someone
  without ZeroNode*) makes a link they open in **Tor Browser**. Pick how long it works, how many downloads, an optional
  password (tell it to them another way) and whether they may send files back. The link has an onion address of its
  own (it doesn't reveal your ZeroNode address); your computer serves it, so ZeroNode must be running. *📥 Ask someone
  for a file* makes a link that only receives. Files sent back land in Downloads → "From drop links".
- **Personal cloud:** Files → **☁ Personal cloud** → *Add a folder*. It appears on your other linked devices by
  itself (in "ZeroNode Cloud" in your home folder; on a home server in ZeroNode's own folder) and stays the same
  everywhere — new files, changes and deletions follow. Old versions and deleted files are kept 30 days (🕘 old
  versions, 🗑 deleted files). If a file was changed on two devices, both are kept: *Keep both* or *Use this version*.
  Link your devices first (Settings → You & your devices). Up to 1000 files per folder.
- **Link previews:** links in chats get a card — ZeroNode websites (name, title, description), contact links and
  group invites. Web links (https://) only get one when you press **🧅 Preview through Tor**, or automatically if
  you turn on Settings → Privacy & safety → *Web link previews*. They're fetched through Tor on a circuit of their
  own, text only; the website never sees your IP. Clicking a web link copies it (open it in Tor Browser).
- **Make it yours:** Settings → **Layout & look** — pick a ready-made look or choose the accent colour, font, chat
  bubbles or lines, compact spacing, the theme (also "like my computer"), the start page, whether ⓘ Details opens by
  itself, and the sidebar's order (↑) and entries (hide what you don't use). **↺ Reset to the default layout** undoes
  it all. The classic window keeps its own, simpler look settings.

Prefer the old window? Settings → Layout & look → **🪟 Window → classic window** (or start with `--classic`).
The rest of this chapter describes the classic window; the new interface has the same pages and actions.


```
┌──────────────────────────────────────────────────────────────────────────────┐
│ ◆ ZeroNode  v8.0.0   node a1b2c3d4e5f6                          🧅 Tor-only   │ ← header
├────────────────┬─────────────────────────────────────────────────────────────┤
│ NAVIGATION     │ [Home ✕] [💬 Alice ✕] ＋                                    │ ← tabs
│ 🏠 Home        │ ← → ⟳ ⌂  🧅 zn://home                                     ⋯ │ ← address bar
│ 💬 Chats   (2) │ ＋ Add friend  📤 Share a file  🌐 New site │ ＋ New group … │ ← toolbar
│   🟢 Alice (2) ├─────────────────────────────────────────────────────────────┤
│   # Family     │                                                             │
│ 👥 People      │                     the current page                        │ ← page
│ 📁 Files       │                                                             │
│ 🌐 Websites    ├─────────────────────────────────────────────────────────────┤
│ 🔒 Groups      │ 😊 🖼 📎 [ Message Alice …                        ] Send ➤   │ ← chat input
│ ⚙ Settings     ├─────────────────────────────────────────────────────────────┤
│ ❓ Help        │ ▸ ACTIVITY   Peer afca1bef authenticated                    │ ← activity
├────────────────┴─────────────────────────────────────────────────────────────┤
│ 2 peers connected · 14 known in the swarm              TX 0 B/s  [Tor ●]     │ ← status bar
└──────────────────────────────────────────────────────────────────────────────┘
```

### Left menu
| Entry | What's there |
|-------|--------------|
| 🔎 **Search** | The search bar's start page: everything people made searchable (sites and groups) |
| 🏠 **Home** | Are you online, **your address** (copy your contact link), a short "get started" list, recent chats, quick actions |
| 💬 **Chats** | All your conversations: friends (🟢 online, unread count) and group chats (`# name`) |
| 👥 **People** | Friend requests (accept / decline / block), your friends, your display name; *Connected now* lists live connections |
| 📁 **Files** | What you share, what you downloaded, what others offer (**fetch**); *Downloads & uploads* shows progress |
| 🌐 **Websites** | Your websites (publish, who can see them, update, pause) and *Sites on ZeroNode* shared with you |
| 🔒 **Groups** | Private groups with their **Files** and **Forum** (the group chat is under Chats) |
| ⚙ **Settings** | You & your devices (address, backup, identities) · Privacy & safety (invisible/stealth mode, password, emergency wipe) · Notifications · Files & downloads (folder, bandwidth, seeding) · Layout & look · Web interface · Network & Tor (bridges) · Updates · Connection doctor · Data usage |
| ❓ **Help** | A short version of this guide (also **F1**) |

Middle-click an entry to open it in a new tab.

### Tabs, navigation, menu
- **＋** opens a tab, **✕** (or middle-click) closes one; every tab has its own history.
- **Middle-click** (mouse wheel) or **Ctrl+click** a link — or a sidebar entry — to open it in a new tab in the
  background, like in a web browser.
- **← → ⟳ ⌂**: back, forward, reload, Home. **⋯**: new/close tab, copy page address, downloads folder,
  your address, **back up / restore identity**, privacy settings, help, activity log, quit.

### Toolbar
| Button | Does |
|--------|------|
| **＋ Add friend** | Paste a friend's contact link or address — that's all |
| **📤 Share a file** | Share a file (into the open group, if a group is open) |
| **🌐 New site** | Publish a folder as a website inside ZeroNode |
| **＋ New group** / **🔑 Join group** / **🔗 Invite…** | Private groups |

### Address bar
| You type | ZeroNode does |
|----------|---------------|
| a contact link `zn://contact/…` or a friend's `xxxx.onion` | adds them / connects to them |
| a site address `zn://site/…` | opens that **ZeroNode website** (these only work inside ZeroNode) |
| a 64-character **file code** | downloads that file |
| `home`, `chats`, `people`, `files`, `sites`, `settings`, `help` … or `zn://…` | opens that page |
| a web link (`https://…` or `http://….onion`) | **not opened** inside ZeroNode — copied so you can use Tor Browser |
| anything else | **searches** your files, offered files, groups and people — on this computer only |

### Activity and status bar
- The line under the page shows the **latest event**; click it for the full log.
- Status badge: **green** = online through Tor (IP hidden); **orange** = Tor not ready, nothing is sent;
  **red** = offline. Click it for details.
- Bottom left: **🟢 friends online · 🔗 saved peers connected · connected now** — click it for the Network page.
  Someone being offline isn't logged (that's normal); the sidebar shows ⚪/🟢 and the Network page when ZeroNode
  tries them again.

---

## 3. Everyday tasks

### Add a friend
1. On **🏠 Home**, click **📋 Copy my contact link** and send it to your friend any way you like (it
   contains your ZeroNode address and display name — nothing about your computer or location).
2. They click **＋ Add friend** and paste it (or paste it into the address bar). You do the same with theirs —
   or one of you simply accepts the other's request under **👥 People**.
3. As soon as you're connected, the request is delivered (**✓ delivered**). Once accepted, your friend
   appears under **💬 Chats**.

You only need one contact: peers introduce each other, and ZeroNode reconnects to people you know
after a restart. Set the name friends see under **👥 People → Your display name**.

### Chat privately
Open your friend under **💬 Chats** and type in the **bar at the bottom**; **Enter** sends
(Shift+Enter = new line).

| Button | Does |
|--------|------|
| 😊 | Emoji |
| 🖼 | Send an image or meme — it shows right in the chat |
| 📎 | Send any file — only this friend can download it; it's never listed publicly |
| GIF | The GIFs from your chats (sent, received, picked before) — search them by name, send one again with a click; nothing to set up, nothing leaves the computer. **Optional: KLIPY** adds search in KLIPY's big GIF library — turn it on with your own free KLIPY key in Settings → 🎞 GIFs. **Manage…** (or Settings → 🎞 GIFs) organises them: ⭐ favourites first in your order, rename them (the search finds your names), hide one from the panel (the chat keeps it), add your own GIFs and delete those. ZeroNode asks KLIPY **through Tor** (KLIPY never sees your IP); the GIF you pick is sent like any picture, so friends never contact KLIPY. KLIPY sees your searches under a random id for this profile |
| 🎤 | Record a voice message: click 🎤, talk, click ⏹ to send (✕ or Esc throws it away; up to 5 minutes). In the new window and the web interface it plays right in the chat. In a browser on another device the microphone works only on the **https://** address (browsers allow it only on secure pages); the browser asks you once |
| 🏷 | Stickers: a panel with **🕘 Recent** and a tab per pack, search by name, one click sends (animated stickers move). **＋ Add stickers** from your pictures (GIFs stay animated), or **🏷 save as sticker** under a picture someone sent. **Manage…** opens Settings → 🏷 Stickers: rename stickers, change their order (⇤ ◀ ▶), move them to another pack (📦), delete them; make, rename, reorder (↑ ↓) and delete packs. Deleting a sticker doesn't remove it from chats where you sent it |

Under every message: **↩ reply** (quotes it), quick reactions (👍 ❤️ 😂 😮), **✏ edit** and **🗑 delete** (your
own messages — changed or removed on both computers), **📌 pin** (pinned messages are listed at the top of the
chat). At the top of every chat (private and group):

- **🔍 search** finds messages in this chat.
- **🔕 mute** — no sound or pop-up from this chat (the unread count still shows).
- **🖼 pictures** — click a picture or GIF to see it big: mouse wheel or pinch to zoom, drag to move, ← → for the next one, Esc to close (new window and web interface).
- **🖼 media** — every photo, voice message and file ever shared in the chat, in one place.
- **💾 export** — save the chat as a **.zip** with every file: open `index.html` in any browser — pictures show, voice messages and audio play, files open from their links; a group's channels each get a section, polls and events are kept. Files that were never downloaded are named but not included. Or save just a web page (.html) or plain text (.txt). The copy is **not encrypted**.

**Drag and drop:** drop files on the window to send them into the open chat, into a group (on the group's pages),
or to share them (anywhere else) — ZeroNode always asks first.

- Under your messages: **⏳ waiting**, **📮 with 2 friends** (see below), **✓ sent**, **✓✓ delivered**.
- **Offline delivery:** when your friend is offline, ZeroNode seals the message so only they can open it and
  leaves it with up to three of your friends who are online. They hand it over when your friend connects — even
  if you're offline by then. They can't read it; they only learn that something from you is waiting for that
  person. Small files (up to 2 MB) travel the same way, sealed. (Switch it off under Settings → Privacy & safety.)
- **Opt-in:** ✍ *typing…* and ✓✓ *read* (Settings → Privacy & safety). Both are off by default because they show
  when you're active.
- **⏱ Disappearing messages** (top of the chat): off, 1 hour, 1 day or 7 days. Your friend sees the same
  setting; messages are deleted on both computers when they expire.
- Images up to 15 MB download and appear automatically; other files have a **⬇ download** button.
- Private chats travel straight to your friend through Tor, end-to-end encrypted, and are stored only on
  your two computers.

### Verify a friend
Click **🔐 verify** at the top of a chat. You both see the same 60-digit **safety code** (and a QR code of it).
Compare it in person or over a call: if it matches, nobody can be in between. Click **✔ The codes match** — the
chat then shows **✔ verified**.

### Share a folder with a friend
In a chat, click **＋ Share a folder with …** and choose a folder. Your friend accepts and picks where to keep
it. From then on the folder stays the same on both computers while you're both online: new files, edits and
deletions sync both ways (files up to 64 MB, up to 1000 files). If you both changed the same file, both versions
are kept ("… (conflict …)"). Files deleted on the other side go to ZeroNode's `folder-trash`, not away for good.
Files of any size work (they're written to disk while they arrive); up to 1000 files per shared folder.

### Share and download files
- **📤 Share a file**: hidden metadata (photo GPS, camera, author names …) is removed first; the activity
  line says what was removed. Others see it under **📁 Files**, or send them its file code (**copy**).
  Files are prepared in the background, one after another — **📁 Files → ⏳ Getting ready to share** shows each
  one's progress (with the time left for big files), and lets you cancel, retry or dismiss. Big files only take
  longer (mostly the time to read them from disk) and use little memory; files over 256 MB are too big to clean of
  metadata and are shared as they are — ZeroNode warns you, so strip metadata yourself first if it matters.
- **Download**: click **fetch** under 📁 Files or paste a file code into the address bar. Progress is under
  *Downloads & uploads*; downloads resume after a restart. A finished download keeps its own name (like a
  browser: `name (2).zip` if that name is taken) and you then help share it — under the same name and file code.
  Files up to 1 TB can be downloaded; ZeroNode first checks there's enough free disk space.
- **After a restart** everything you shared (publicly and in groups) and everything you seed is shared again
  automatically. Big files aren't re-read: their fingerprints are kept (not when a password is set — then
  they're re-read). A file that was moved or deleted shows up under ⏳ with **retry** / **dismiss**.
- File lists update by themselves (a file someone stops sharing disappears right away); **⟳ / F5** or
  **🔄 Refresh** on 📁 Files and on a group's page asks everyone connected for their current list.
- **Waiting list:** a download nobody online has yet is remembered (*Downloads & uploads → ⏳ Waiting for someone
  who has it*, also after a restart) and starts by itself when someone who has it connects.
- **One download at a time:** each download has **⏸ pause / ▶ resume** and a priority — **first** (gets more of the
  connection), **normal**, **later** (waits until the others are done).
- **Watch or listen while downloading:** for audio/video, **⏩ download in order** fetches it front to back, then
  **▶ play what's there** opens it in your player. (In order is a bit less private — the request pattern is
  file-shaped — so it's off by default.)
- **Seeding:** 📁 Files shows how much of each file you've uploaded and how many are downloading it right now.
  ⚙ Settings → 🌐 Network → *Seeding*: stop seeding downloaded files after you've shared them 1×–10× their size
  (your own files are never stopped), and/or pause seeding while you download.
- **🏷 Tags:** give files your own labels (📁 Files → 🏷); the search bar finds them (`#holiday`).
- **📥 Shared with me** (under 📁 Files): every file friends sent you in chats and every file posted in your
  groups' chats, in one list.
- ZeroNode never runs programs it downloaded. Text and PNG/GIF images can be **previewed safely** inside
  ZeroNode; other files open in another app only after a warning.

### Publish a website
Websites on ZeroNode exist **only inside the ZeroNode network**. There's no web server and no web or onion
address: when someone opens your site, their ZeroNode asks yours for the files over the same encrypted
connection used for chat. Tor Browser, a normal browser or any other program has nothing to connect to.

1. Put your site in a folder (with an `index.html`), click **🌐 New site** and choose the folder.
2. Choose **who can see it**: *everyone on ZeroNode* (anyone connected to you, directly or through the swarm),
   *only my friends*, or *members of one of your private groups*. You can change this any time on the site's page.
   A group's page also has **＋ Publish a website for this group** and **📝 Start a blog for this group**.
3. ZeroNode copies the folder (removing metadata from images and documents). The site appears under
   *Sites on ZeroNode* for the people allowed to see it. **📋 Copy address** gives its `zn://site/…` address.
4. **🔄 Update from a folder…** publishes a new version at the same address; **⏸ Pause** hides it from
   everyone; **🗑 Delete** removes it.

Good to know: only static files are shared (HTML, CSS, images, text) — no code runs on your computer. Your
ZeroNode checks who's asking on every request; a friends-only site isn't even listed to anyone else, and
someone who has the address but isn't allowed simply gets "not found". Visitors can see that your ZeroNode
hosts it (that's how they reach it) — for a site you don't want tied to your usual identity, run it from a
separate ZeroNode profile.

**Your site stays up while you're offline.** Everyone who visits a site keeps a copy (up to 50 MB per site,
500 MB in total) and shares it with others while you're offline:
- Every version you publish is **signed** with your identity. Visitors check each file against your
  signature, so nobody can change your site.
- **The newest version always wins.** When you update, a small signed note announcing the new version spreads
  through the network, and everyone keeping a copy fetches just the changed files. ZeroNode remembers the
  newest version it has seen of every site and never goes back to an older one. If the newest version isn't
  available from anyone online, the page says so ("a newer version exists …") instead of quietly showing old
  content.
- **Group sites** are served, listed and kept only for members who have proven their membership (the same check
  that protects group chats); outsiders don't even learn they exist. Members who leave drop their copy.
- **Friends-only sites** are kept only by your friends, and they only show them to people holding a pass
  from you (valid for 3 days, renewed while you're friends).
- Making a site friends-only removes non-friends' copies; **🗑 Delete** removes every copy as people hear of
  it. Anything someone already saw could have been saved by them, of course.

### Share a whole folder publicly
**📁 Files → 📦 Share a whole folder (as one item)** shares every file (metadata removed) plus a list that ties them
together. Others see one item; opening it shows the files with **⬇ Download all** and **📁 Put the downloaded
files together in a folder**.

### Follow a site
Under every site page ZeroNode adds **🔔 Follow** (also on 🌐 Websites → Sites on ZeroNode). When a followed site
publishes a new version you get a notification, it's marked **● new version** under 🌐 Websites → Following, and
ZeroNode keeps an up-to-date copy.

### Guestbook
Every ZeroNode website has a **💬 Guestbook** link at the bottom (added by ZeroNode — sites can't run code).
Visitors write a message; it reaches the site's owner, who **✔ approves** or **✕ rejects** it on the site's page.
Approved messages become part of the signed site, so they also show while the owner is offline. Blog posts have
their own **💬 Comments on this post** link that works the same way.

### Make a website without HTML
**🌐 Websites → ✏ Make a website here**: pick a template — 📄 simple page, 🎨 portfolio, 📚 wiki/notes, 🎉 club/group
page — and the editor opens: pages on the left, the page's title and text on the right, with buttons for bold,
italic, headings, lists, quotes, **🔗 Link to a page** and **🖼 Insert image** (metadata removed). **💾 Save &
publish** (Ctrl+S) publishes a new signed version right away. On the site's page: **✏ Edit the pages**, **🎨 Change
the look** (Clean, Dark, Paper).

**📈 Visitors:** each of your sites' pages shows views and visitors for the last 7 days — counted only on your
computer, as numbers (never who). Visits to copies other people keep of your site can't be counted.

### Start a blog
**🌐 Websites → 📝 Start a blog**: give it a name and choose who can read it. On the blog's page, **✍ Write a new
post** opens an editor: write in Markdown (`# heading`, `**bold**`, `*italic*`, `[link](…)`, `- list`, `> quote`),
add images with **🖼 Add image**, then **Publish**. ZeroNode builds the pages and publishes a new signed version —
copies that visitors keep update by themselves.

### Websites that are apps (JavaScript)
Some sites are really apps — a circuit simulator, a game, a drawing tool — and need JavaScript. ZeroNode's own viewer
never runs scripts, so those sites show a banner **⚙ This site is an app … ▶ Open it in your browser** (your own
sites have **▶ Run it in your browser** on their page). After a warning, ZeroNode opens the app in your normal web
browser from a tiny server on your own computer only (a secret local address, never reachable from the network).
Every page it serves is forbidden to contact anything except its own files — so the app can't reach the internet or
reveal your IP. Clicking a link to an outside website would still open that website normally, so only do this for
sites you trust. It works while ZeroNode runs; the files still come over ZeroNode (from the owner or a verified copy).

### Visit a website
Open **🌐 Websites**: *Sites on ZeroNode* lists the sites people you're connected to share with you (👥 =
friends only). Click one, or paste a `zn://site/…` address into the address bar. Pages open with scripts,
forms and plugins switched off and images re-encoded; a page can only load its own site's files, its links
can only lead to other ZeroNode sites, and it can never press buttons inside ZeroNode. Ordinary web and
onion links are never opened.

**★ Bookmarks:** press **Ctrl+D** (or ⋯ → Bookmark this site) on a site; bookmarks appear in a bar under the
toolbar and on the Websites page. **Search:** words typed into the address bar also search site names and the text
of sites you keep copies of.

If the owner is offline, the page comes from someone's verified copy and a line at the top tells you which
version you're seeing. Sites you visit are kept as copies to help others (turn this off, or remove all copies,
at the bottom of **🌐 Websites**). Keeping a copy means people you're connected to can see that you have it.

### Group chats
Group chats work like private chats: **↩ reply**, reactions (counted per emoji), **✏ edit** / **🗑 delete** your own
messages (for everyone — other members' ZeroNode ignores edits of messages that aren't yours), **📌 pin** (on
this computer), **🔍 search**, 🎤 voice messages. Members who were offline get everything when any member is online.

**@mentions:** type `@` in a group chat to pick who to mention (owners and admins can use `@everyone`). The person
gets a notification and it appears under **🔔 Mentions** in the sidebar — together with replies to your forum posts
and comments. People find you by your display name (or the first 8 characters of your id).

**Who can write** (set by the owner or an admin, at the top of the chat): everyone · **📢 only owner & admins**
(an announcement group — members read and react) · **🐢 slow mode** (one message per member per 30 s or 5 min).
Every member's ZeroNode enforces it, so a modified app can't get around it.

### Polls, events and moderation in groups
At the top of a group chat: **📊 poll** (a question with answers; members vote, counts update live) and **📅 event**
(what, when, where; members answer ✔ I'm in / ? maybe / ✕ can't). **⏱ Disappearing messages** for the whole group
can be set by the owner or an admin — every member deletes older messages. Owners and admins can **🛡 remove** other
members' messages and files (other members' ZeroNode checks that the removal really comes from an owner/admin).

**📅 Reminders:** for events you answered ✔ or ?, ZeroNode reminds you 15 minutes before and when it starts
(switch it off under Settings → Privacy & safety).

### Group notes and tasks
On a group's page: **📝 Notes** — shared pages everyone in the group can read and edit (plans, packing lists, how-tos;
**bold**, *italic*, lists and headings work). Whoever started a note, the owner and admins can delete it.
**✅ Tasks** — the group's to-do board with three columns (To do · Doing · Done): anyone adds a task, **takes it**,
and moves it along with ◀ ▶. Notes and tasks are encrypted for members only and never disappear with the chat.

**Offline delivery in groups:** if you post while nobody else in the group is online, ZeroNode seals the post for
the members it saw most recently and leaves it with friends who are online (like private messages). The first of
those members to come back gets it and passes it on to the rest of the group.

### Use ZeroNode on several computers (linked devices)
Settings → **Identity** → **📱 Your devices**. On the computer you already use: **＋ Link a new device** shows a code
(valid 10 minutes, once). On the new computer: **🔗 Link this computer to my other device** and paste it. The first
computer asks you to confirm — both show the same short code.

Linked computers share your friends, private chats (history and every new message), groups, bookmarks and muted
chats. Your friends see **one** contact: a message from any of your computers lands in the same chat, and their
messages reach whichever of your computers is online. Each computer keeps its own keys — nothing secret is copied.
Only link computers that are yours (a linked computer can read and send your messages). **unlink** stops it at once,
for you and for your friends. To keep a folder the same on your computers, use **Share a folder** in the chat with
your other device (it appears as a friend, 📱 + its name).

### Introduce friends to each other
In a chat, **🤝 introduce** picks another friend: both get each other's contact card (and whether you verified
them) under **👥 People → Introductions** and can add each other with one click.

### Private groups
1. **＋ New group** → choose a name.
2. Open the group and click **🔗 Invite…**; send the invite text **privately** (it's the key to the group).
3. Your friend clicks **🔑 Join group** and pastes it.

The group's chat is under **💬 Chats** (`# name`); its **Files** and **Forum** are under **🔒 Groups**.
Messages reach every member even if they aren't connected to each other directly (members pass new posts on).

**Forum:** only the owner and admins start posts; every member can comment on them (and reply to comments).
**✍️ New post…** opens the composer: a title, a **flair** (pick Announcement, Question, Idea, Event … or type
your own), a **color** chosen by name (Blue, Sky, Green, Gold, Orange, Red, Pink, Purple, Grey), tags, and the text
with buttons for **bold**, *italic*, ~~strike~~, `code`, lists, quotes and headings (select text, then click). A
live preview shows how it will look; the owner and admins can **📌 pin** a post to the top. Ctrl+Enter posts.
**🗑 delete** removes your own post or comment for everyone (the owner and admins can remove anyone's); deleting a
post removes its comments too, and both are erased from every member's computer. **✏ edit** changes your own post
or comment for everyone (marked "edited"). **👍** upvotes a post or comment; sort by **Best 👍** to see the most
liked first.
Group data only goes to members who have proven membership, so outsiders can't tell the group exists.
The group page's member list shows only people who proved they hold the group's key (or posted in it) — being
your friend or being connected to you doesn't make anyone a member. Two groups may have the same name; joining
a group you're already in again changes nothing.

Owners can promote/demote, ban and rotate the key from the group page (admins can promote, demote and ban):
- **Ban / kick:** the member gets nothing from the group any more (no messages, files or new key), and is told so.
  The group's key is changed by itself, so they can't come back with a new identity; members get the new key
  automatically, and all invite links made before are dead — share a new one. Only the owner's ZeroNode can change
  the key: if an admin removes someone while the owner is offline, nobody new is let in until the owner is back (for
  up to 7 days). A second identity that was already in the group before has to be removed too.
- **🔒 Disable invite:** nobody new gets in, even with the link; existing members aren't affected.
- **🎟 Limited invite link:** valid for 1 hour … 30 days and/or for 1, 5 or 25 people. It doesn't contain the
  group's key — your ZeroNode checks it and lets the person in — so an expired or used-up link is really dead (you
  need to be online when it's used). Active links are listed on the group page with **revoke**.
- **🔑 Rotate secret:** changes the key by hand and makes old invite links useless. Members who were offline at that moment get the new key
  automatically when they next connect; banned members don't.
- Role, ban, invite and rule changes are signed and kept, so members who were offline catch up when they come back,
  and an old change can't be replayed to undo a newer one.

**Handing a group over:** the owner can click **👑 make owner** next to any member. When an owner clicks **Leave
group**, ZeroNode first asks who should take over (an admin or a member). Leaving without choosing hands the group to
the longest-serving admin — or, if there's none, the group continues without an owner (chat, files and websites keep
working; the rule, invite link and key stay as they are). The hand-over is signed and kept in the group's history,
so members who were offline learn about it when they come back; a hand-over that isn't signed by the current owner
is ignored. If the group was listed in ZeroNode search, the listing is withdrawn.

### Privacy screen (streaming and screen sharing)
Anything that would let someone reach you, join your groups or learn your user name is **hidden on screen by
default**: your onion address, contact link, group invite links, QR codes, safety codes and folder paths show as
`•••••` — on pages, in the activity log, the network popover and the terminal. Press **👁** (next to ⋯ in the
address bar, or **Ctrl+Shift+H**) to show them for 60 seconds; **🙈** hides them again right away. **📋 Copy**
buttons copy the real value without ever showing it. You can switch the privacy screen off under Settings →
Layout & look.

### When something goes wrong
If something unexpected fails, ZeroNode keeps running and saves a **problem report** on your computer (your
addresses, ids and folders are masked in it). **Settings → 🩺 Connection doctor → 🧾 Problem reports → 📂 Open the
folder** — send the newest one to the developer. ZeroNode never sends anything by itself.

### When something doesn't connect
**Settings → 🩺 Connection doctor** checks Tor, your address, connections and modes that limit who can reach you
(stealth, invisible, paused transfers) and shows for each friend why they're not connected right now — each with a
fix. **📊 Data usage** shows what ZeroNode sent and received today, over the last 7 days, by feature and by peer
(counted on your computer only).

### Use ZeroNode from a browser (web interface)
**Settings → 🖥 Web interface → turn on** and choose a password (at least 10 characters).

- **This computer only** (the default): open `http://127.0.0.1:8765` in a browser on the same computer.
- **Devices in my home network**: other devices at home open `https://<this computer's address>:8765`. The browser
  warns once about the certificate (ZeroNode made it itself) — check it shows the fingerprint from the settings.

It shows the same pages and does the same things: chats (with a message bar and file sending — drop files on it),
groups, notes, files, settings. When the app would ask something in a small window, the browser asks instead.
Websites made with ZeroNode and the website editor still open only in the desktop app.

> ⚠ **Never make it reachable from the internet** — don't forward its port on your router, no DMZ, no reverse proxy.
> Away from home, connect to your home network with a VPN (WireGuard, Tailscale) or an SSH tunnel.

### On your phone
Open the web interface on your phone (in your home network, or through your VPN). It switches to a phone layout:
tabs at the bottom (Home · Chats · Files · More), lists full screen, and **←** to go back. **Install ZeroNode on this
phone** adds it to your home screen like an app — on Android with the browser's install button, on iPhone with
Share → *Add to Home Screen*. Nothing is kept on the phone; when your ZeroNode isn't reachable it tells you.
In the home network the address uses ZeroNode's own certificate, so some browsers only offer *Add to Home screen*
instead of a full install — it works the same.

### Run ZeroNode on a home server
On a Debian 12/13 machine or container (for example a Proxmox LXC): download the release's `zeronode-source.zip`,
unpack it and run `sudo ./install-server.sh`. It installs everything (no Docker), asks for the web interface's
password and starts ZeroNode as a service that's always on. Then open the address it prints, and **link the server
as one of your devices** (Settings → Identity → 📱 Your devices) — it keeps your messages, files, websites and groups
reachable while your computers are off. `sudo ./install-server.sh --web-setup` changes the password later; signed
updates install themselves.

### Settings worth knowing
| Setting | What it does |
|---|---|
| 👻 Invisible mode | Stay connected, but friends see you as offline |
| 🕶 Stealth mode | Only your friends can even reach your address (Tor client authorization). New people can't add you while it's on — you can still add them |
| 🔔 Notifications | Desktop notifications for new messages; the text is hidden unless you switch that on |
| 🔊 Sound / 🌙 Quiet hours | A chime or pop for new messages (or off); quiet hours (e.g. 22:00–07:00) mean no sounds or pop-ups at night — messages still arrive and the counts still show |
| 🌉 Tor bridges | snowflake / obfs4 / webtunnel for networks that block Tor (used from the next start) |
| 🔒 Password | Encrypts your keys, chats, friends, groups and settings on disk; asked at every start. Downloads and shared files aren't encrypted. A forgotten password can't be recovered |
| 🧨 Wipe everything | Emergency: overwrites and deletes this profile and closes ZeroNode (type WIPE to confirm) |
| ⏲ Auto-lock | Lock the window after 5–60 idle minutes (Ctrl+Shift+L or ⋯ → Lock now locks at once); unlock with the password. Messages keep arriving meanwhile |
| 🎭 Decoy password | A second password that opens a separate, harmless profile instead of yours — for when someone forces you to unlock. Your files don't show whether a decoy exists. Open the decoy once yourself and make it look used |
| 💾 Full backup | Identity, friends, chats, groups, settings, websites and blogs in one encrypted file (⋯ menu or Settings → Your address). Restoring creates a separate identity |
| 🌍 Language | Deutsch, Español, Français, Magyar for the window's navigation, toolbar, menu, input bar, page titles and the Home page |
| 👤 Profiles | Separate profiles — each its own identity, friends, groups and chats, nothing links them (e.g. Work and Personal, or one for a public site). Switch or make one with 👤 at the bottom of the sidebar (or Settings → You & your devices); ZeroNode closes and opens again with it. **🗑 delete** removes another profile for good (type its name to confirm; its keys and chats are overwritten first) — not the one in use, not the main profile. Only on the computer itself, not from another device's browser |
| 📂 Downloads folder | Where downloaded files are saved (Settings → Files & downloads). Files you downloaded before stay where they are |
| ⬇⬆ Bandwidth / ⏯ | Download and upload limits; pause and resume every transfer |
| 🎨 Theme & text size | Dark or light; page text 90–150 % |
| 🗕 Keep running in the background / 🚀 Start with the computer | On by default: closing the window keeps ZeroNode running (tray icon on Windows, minimized to the taskbar elsewhere). Start it (in the background) when you log in |

The **welcome guide** (name → contact link with QR code → first friend) appears on the first start; Settings →
Layout & look shows it again. Your **contact link has a QR code** on Home, too.

Optional extras (installed with `pip install …` in ZeroNode's Python, not needed otherwise): `sounddevice` (recording voice messages on Windows/macOS — Linux can use `arecord`), `PyMuPDF` (PDF page
previews; without it you get a safe summary of the PDF).

### Back up your identity
**⋯ → Back up identity…** saves a password-protected copy of your address and keys; **⋯ → Restore
identity…** brings it back on a new computer.

**🛟 Backup kept by friends** (Settings → You & your devices): your full backup — identity, friends, chats,
groups — encrypted with a password you choose and stored on the friends you pick (2–3 is good). Friends can't read
it; friends who are offline get it when they're next online. On a new computer: **🛟 Restore from a friend**, paste
**one** of those friends' contact links and the password — the friend has to be online. Use a long password: it
can't be reset, and it's the only thing protecting the backup. You can switch off keeping friends' backups (up to
25 MB each) on the same page.

### Search
Use the **🔎 search bar** at the top right of the window (or **Ctrl+K**), type your words and press **Enter** — or
click **🔎 Search** in the left menu. (Words typed into the address bar work too.) Results come from what's already on your
computer: your files, files peers advertised, your groups and peers, **messages in all your chats** and sites.

### ZeroNode search (sites and groups)
Owners decide what can be found:
- **A website:** on its page, **🔎 Searchable → make it searchable** (only sites visible to everyone). ZeroNode
  publishes its name, a short description, keywords taken from its text and your address, so people can reach it.
- **A group you own:** on the group's page, **List it in ZeroNode search…** — give a description and choose whether
  anyone can join directly or people **ask to join** and you **✔ let them in** one by one. The group's chat and files
  stay members-only.

Everything listed is described by a small card signed by its owner; the cards spread between ZeroNode users and
each computer keeps its own directory. So when you search in the **🔎 search bar**, **the search happens on your
computer — your words are never sent to anyone.** Results show sites (click to open) and groups (**＋ join** or
**🔑 ask to join**). **🌐 Websites → 🔎 Browse searchable sites & groups** lists everything. Stopping the listing
removes it from everyone's results as the update spreads.

### Spam protection
Friend requests from strangers must include a small puzzle (solved automatically in ~0.3 s), and each peer can
send one request per minute — floods of fake requests are ignored.

---

## 4. Keyboard shortcuts

| Keys | Action |
|------|--------|
| Ctrl+T | New tab |
| Ctrl+W | Close tab |
| Ctrl+Tab / Ctrl+Shift+Tab | Next / previous tab |
| Ctrl+L | Jump to the address bar |
| Alt+← / Alt+→ (or mouse back/forward buttons) | Back / forward |
| F5 or Ctrl+R | Reload |
| F1 | Help |
| Alt+1 … Alt+8 | Home, Chats, People, Files, Websites, Groups, Settings, Help |
| F6 | Move between sidebar, page, address bar and message input |
| Ctrl+Shift+H | Show private info for 60 s (privacy screen) |
| Ctrl+Shift+L | Lock now |
| Ctrl+Shift+R | Read the page aloud (system speech) |
| Ctrl+D | Bookmark the site you're viewing |
| Ctrl+K | Jump to the 🔎 search bar |
| Middle-click / Ctrl+click a link | Open it in a new tab (in the background) |
| Esc (in the address bar) | Cancel typing |

---

## 5. Privacy in one minute

- Only your **onion address** is ever shared — never your IP.
- Connections are end-to-end encrypted and signed; nobody can pretend to be one of your peers.
- Files are cleaned of metadata before sharing.
- Web links are never loaded inside ZeroNode.
- Optional: a password encrypts your profile on disk; stealth mode hides your address from everyone but friends.
- ZeroNode is **Tor-only**: there's no setting that could expose your IP. If Tor isn't running,
  nothing is sent at all.
- `--unlisted` (advanced) asks other peers not to pass your address on to others.

---

## 6. Troubleshooting

| Problem | Try |
|---------|-----|
| Stuck before "Tor onion service active" | Wait 2–3 minutes. On networks that block Tor, start with `--tor-bridges snowflake` (or `obfs4`). |
| A friend doesn't connect | Both of you must be online with Tor ready. Check you pasted the whole `.onion` line. Saved peers retry automatically (after 2, 4, 8 … minutes). |
| A file doesn't download | Someone who has it must be online. Check 📦 Transfers; it resumes by itself. |
| Test everything over real Tor | `python zeronode.py --live-test --tor` (takes a few minutes). If a step fails, it prints the path of a report file with every node's log (addresses masked) |
| Want to see what's happening | Click the activity line to open the full log. The Windows app also writes `zeronode.log` in your ZeroNode folder. |
| Windows blocks the app | **More info → Run anyway** (the app isn't signed by Microsoft). |
| Linux AppImage doesn't start | Make it executable (`chmod +x`). On very minimal systems: `./ZeroNode-x86_64.AppImage --appimage-extract-and-run`. |

### Where ZeroNode keeps its data
`~/.zeronode` on Linux/macOS, `C:\Users\<you>\.zeronode` on Windows:

| Item | What it is |
|------|------------|
| `identity_*.pem`, `onion_key` | Your identity and onion address — **back these up** (⋯ → Back up identity…) |
| `known_peers.json` | Saved peers (onion addresses only) |
| `sites/` | Your websites (their files, settings and signed versions) |
| `site-copies/` | Copies of other people's sites you help keep online |
| `settings.json`, `vault.json` | Your settings; the password check (only if you set a password) |
| `mailbox.json` | Sealed messages you hold for friends' friends (unreadable to you) |
| `shared_folders.json`, `folder-trash/` | Folders shared with friends; files deleted by the other side |
| `blogs/`, `voice/` | Your blog posts (Markdown); voice messages you recorded |
| `friends.json`, `dms/` | Your friends and your private chats |
| `thumbs/` | Small previews of images/memes from chats |
| `groups/` | Your groups (keys, chat, forum) |
| `downloads/` | Finished downloads |
| `tor-bundle/`, `tor-data/` | Tor (updates are installed here automatically) |
| `zeronode.log` | Log of the Windows app |

Deleting the folder resets ZeroNode completely (new identity, no groups, no saved peers).
