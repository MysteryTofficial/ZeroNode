# Third-party notices

ZeroNode itself is © 2026 The ZeroNode authors and licensed under the GNU General Public License v3.0 or
later (see `LICENSE`). It uses and, in the app builds (`.exe` / AppImage), bundles the following software and
content. All of these licenses are compatible with the GPL v3.

## Bundled in the app builds

| Component | License | Notes |
|---|---|---|
| **Tor** (Tor Expert Bundle) | 3-clause BSD | The bundle's `docs/` folder with all license texts is always shipped with it. ZeroNode is not made or endorsed by The Tor Project; "Tor" is their trademark. |
| OpenSSL (inside the Tor bundle) | Apache-2.0 | License text in the Tor bundle's `docs/`. |
| libevent (inside the Tor bundle) | 3-clause BSD | License text in the Tor bundle's `docs/`. |
| lyrebird, conjure (pluggable transports in the Tor bundle) | BSD-style | License texts in the Tor bundle's `docs/`. |
| **Python** | PSF License Agreement | <https://docs.python.org/3/license.html> |
| **Tcl/Tk** | BSD-style (Tcl/Tk license) | <https://www.tcl.tk/software/tcltk/license.html> |
| **cryptography** | Apache-2.0 or BSD-3-Clause (dual) | Includes OpenSSL (Apache-2.0). |
| **blake3** (Python bindings) | CC0-1.0 or Apache-2.0 (dual) | |
| **tkinterweb** / **Tkhtml** | MIT / BSD-style | |
| **Pillow** | MIT-CMU (HPND) | |
| **certifi** | MPL-2.0 | Mozilla's list of trusted certificate authorities, used when the system's list can't be found. Source: <https://github.com/certifi/python-certifi> |
| **tkinterdnd2** / **tkdnd** | MIT / BSD-style (Tcl license) | Drag & drop of files onto the window. Source: <https://github.com/Eliav2/tkinterdnd2>, <https://github.com/petasis/tkdnd> |
| **pywebview** (Windows build only) | BSD-3-Clause | The window of the new interface. Source: <https://github.com/r0x0r/pywebview> |
| **pythonnet**, **clr_loader** (Windows build only) | MIT | Used by pywebview to reach Windows' web view. |
| Microsoft **WebView2** SDK files (Windows build only) | Microsoft WebView2 SDK license (redistributable) | The small loader files pywebview ships; the web view itself is part of Windows (Edge WebView2 runtime) and isn't bundled. On Linux the system's own GTK and WebKitGTK are used — nothing is bundled. |
| **pystray** (Windows build only) | LGPL-3.0 | You may replace it: the complete source of ZeroNode and the build script (`packaging/build.py`) are public, so the app can be rebuilt with a modified pystray. |
| **PyInstaller** bootloader (used to build the apps) | GPL-2.0 with the bootloader exception | The exception allows bundling programs under any license. |

## Content inside `zeronode.py`

| Content | License | Attribution |
|---|---|---|
| Emoji graphics for the emoji picker | CC-BY 4.0 | **Twemoji** 15.1 — Copyright © Twitter, Inc. and other contributors, <https://github.com/jdecked/twemoji>, licensed under CC-BY 4.0 (<https://creativecommons.org/licenses/by/4.0/>). Resized to 22 px. |

## Downloaded at run time (not part of ZeroNode)

- When the Tor bundle is missing, ZeroNode downloads the official Tor Expert Bundle from
  `dist.torproject.org` and checks its signature against the Tor Project's pinned signing key.
- Optional extras a user may install themselves: `sounddevice` (MIT), `PyMuPDF` (AGPL-3.0 — only used if
  the user installs it; ZeroNode never bundles it).

The same summary is shown in the app under **❓ Help → ⚖ Legal**.
