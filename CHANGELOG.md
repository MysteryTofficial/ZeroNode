# Changelog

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
