# Security policy

## Reporting a vulnerability

Please **don't open a public issue** for security problems. Report them privately through GitHub:
**Security → Report a vulnerability** on this repository (a private security advisory). Include what you
found, how to reproduce it, and which version you used (shown in the window's title bar and under
⚙ Settings → ⬆ Updates).

You'll get an answer as soon as possible. Once a fix is released, the advisory is published with credit to you
(unless you prefer not to be named).

## Supported versions

Only the latest release gets security fixes. The built-in updater checks for new versions through Tor.

## Verifying releases

- Every release file — `zeronode-source.zip`, the AppImage and the `.exe` — is signed with the project's Ed25519
  release key (`<file>.sig`). The public key is pinned in `zeronode.py` (`RELEASE_SIGNING_PUBKEY`), and the app
  refuses updates that aren't signed with it or aren't newer.
- `SHA256SUMS.txt` in each release lists the checksums of all files.
- The app builds (`.exe` / AppImage) are built by GitHub Actions from the tagged source (see
  `.github/workflows/build.yml`).

## Scope

ZeroNode has no servers: everything in scope is the software in this repository. Problems in Tor itself should be
reported to The Tor Project (<https://support.torproject.org/>).
