#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 The ZeroNode authors
#
# ZeroNode as an always-on server with a web interface — for Debian 12/13 (also in a Proxmox LXC container) and
# Ubuntu. No Docker: a system user, a Python virtual environment, Tor, and one systemd service.
#
#   sudo ./install-server.sh              install, or update to the version in this folder
#   sudo ./install-server.sh --web-setup  change the web interface's password / port / who can reach it
#   sudo ./install-server.sh --uninstall  remove the program (your data stays until you delete it)
#
# Run it from the unpacked zeronode-source.zip of a release (check its signature first — see README).
set -euo pipefail

APP_DIR=/opt/zeronode
DATA_DIR=/var/lib/zeronode
SVC_USER=zeronode
UNIT=/etc/systemd/system/zeronode.service
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd /   # (commands below run as the service user, who can't read root's home folder)

say() { printf '\n==> %s\n' "$*"; }
die() { printf 'ERROR: %s\n' "$*" >&2; exit 1; }
as_svc() { runuser -u "$SVC_USER" -- env ZERONODE_HOME="$DATA_DIR" HOME="$DATA_DIR" "$@"; }

[ "$(id -u)" -eq 0 ] || die "run it as root:  sudo ./install-server.sh"
command -v apt-get >/dev/null 2>&1 || die "this installer is for Debian/Ubuntu (apt)."
command -v systemctl >/dev/null 2>&1 || die "systemd is needed (Debian LXC templates have it)."

warn_box() {
  cat <<'EOF'

  ┌──────────────────────────────────────────────────────────────────────────────┐
  │ ⚠  NEVER make the web interface reachable from the internet.                │
  │    No port forwarding on your router, no DMZ, no reverse proxy to the       │
  │    outside. Whoever gets in can read and send your messages.                │
  │    Away from home: connect to your home network with a VPN (WireGuard,      │
  │    Tailscale) or an SSH tunnel:  ssh -L 8765:127.0.0.1:8765 you@server      │
  │    ZeroNode itself needs NO open ports: it reaches the world only via Tor.  │
  └──────────────────────────────────────────────────────────────────────────────┘
EOF
}

case "${1:-}" in
  --uninstall)
    say "Removing the ZeroNode service and program"
    systemctl disable --now zeronode 2>/dev/null || true
    rm -f "$UNIT"
    systemctl daemon-reload
    rm -rf "$APP_DIR"
    echo "Done. Your identity, chats and downloads are still in $DATA_DIR."
    echo "To delete them too (can't be undone):  rm -rf $DATA_DIR && userdel $SVC_USER"
    exit 0 ;;
  --web-setup)
    [ -x "$APP_DIR/venv/bin/python" ] || die "ZeroNode isn't installed yet — run  sudo ./install-server.sh  first."
    as_svc "$APP_DIR/venv/bin/python" "$APP_DIR/zeronode.py" --web-setup
    systemctl restart zeronode
    warn_box
    exit 0 ;;
  "") ;;
  *) die "unknown option $1 (use --web-setup or --uninstall)" ;;
esac

[ -f "$SRC/zeronode.py" ] && [ -d "$SRC/zeronode_parts" ] || die "run it from the unpacked ZeroNode source folder."
NEW_VERSION="$(sed -n 's/^__version__ = "\(.*\)"/\1/p' "$SRC/zeronode.py" | head -n1)"
[ -n "$NEW_VERSION" ] || die "couldn't read the version from zeronode.py"

say "Installing ZeroNode $NEW_VERSION (server)"
DEBIAN_FRONTEND=noninteractive apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq python3 python3-venv python3-pip ca-certificates >/dev/null
python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' || die "Python 3.10 or newer is needed."

say "System user '$SVC_USER' and folders"
id "$SVC_USER" >/dev/null 2>&1 || useradd --system --home-dir "$DATA_DIR" --shell /usr/sbin/nologin "$SVC_USER"
install -d -m 0700 -o "$SVC_USER" -g "$SVC_USER" "$DATA_DIR"
install -d -m 0755 -o "$SVC_USER" -g "$SVC_USER" "$APP_DIR"

WAS_RUNNING=0
systemctl is-active --quiet zeronode 2>/dev/null && WAS_RUNNING=1
[ "$WAS_RUNNING" -eq 1 ] && { say "Stopping the running service for the update"; systemctl stop zeronode; }

if [ "$SRC" != "$APP_DIR" ]; then
  say "Copying the program to $APP_DIR"
  for f in zeronode.py LICENSE THIRD_PARTY_NOTICES.md README.md requirements.txt install-server.sh; do
    if [ -f "$SRC/$f" ]; then install -m 0644 "$SRC/$f" "$APP_DIR/$f"; fi
  done
  chmod 0755 "$APP_DIR/install-server.sh" 2>/dev/null || true
  rm -rf "$APP_DIR/zeronode_parts" "$APP_DIR/docs"
  cp -r "$SRC/zeronode_parts" "$APP_DIR/"
  if [ -d "$SRC/docs" ]; then cp -r "$SRC/docs" "$APP_DIR/"; fi
  find "$APP_DIR" -name '__pycache__' -prune -exec rm -rf {} +
fi
chown -R "$SVC_USER:$SVC_USER" "$APP_DIR"   # (signed updates replace these files by themselves)

say "Python libraries (in $APP_DIR/venv)"
[ -x "$APP_DIR/venv/bin/python" ] || as_svc python3 -m venv "$APP_DIR/venv"
as_svc "$APP_DIR/venv/bin/pip" install -q --upgrade pip
as_svc "$APP_DIR/venv/bin/pip" install -q "cryptography>=41" "blake3>=0.3" "Pillow>=11.0" "certifi>=2024.2.2"

if ls "$DATA_DIR"/tor-bundle/tor/tor* >/dev/null 2>&1 || ls "$DATA_DIR"/tor-bundle/*/tor >/dev/null 2>&1; then
  say "Tor is already installed (ZeroNode keeps it up to date)"
else
  say "Downloading Tor (the official bundle from torproject.org; its signature is checked)"
  as_svc "$APP_DIR/venv/bin/python" "$APP_DIR/zeronode.py" --install-tor
fi

if ! as_svc "$APP_DIR/venv/bin/python" -c "
import json, os, sys
from pathlib import Path
p = Path(os.environ['ZERONODE_HOME']) / 'settings.json'
try:
    sys.exit(0 if json.loads(p.read_text()).get('web_password') else 1)
except Exception:
    sys.exit(1)" 2>/dev/null; then
  say "Web interface: choose its password"
  warn_box
  as_svc "$APP_DIR/venv/bin/python" "$APP_DIR/zeronode.py" --web-setup
fi

say "systemd service"
cat > "$UNIT" <<EOF
[Unit]
Description=ZeroNode (always-on node with web interface)
After=network-online.target
Wants=network-online.target

[Service]
Type=simple
User=$SVC_USER
Group=$SVC_USER
Environment=ZERONODE_HOME=$DATA_DIR
Environment=HOME=$DATA_DIR
Environment=PYTHONUNBUFFERED=1
# Optional: ZERONODE_PASSWORD=... if you gave the profile a password (chmod 600 that file!)
EnvironmentFile=-/etc/zeronode.env
WorkingDirectory=$DATA_DIR
ExecStart=$APP_DIR/venv/bin/python $APP_DIR/zeronode.py --server
Restart=always
RestartSec=5
NoNewPrivileges=yes
UMask=0077
# (No filesystem sandboxing options here: they fail in unprivileged LXC containers.)

[Install]
WantedBy=multi-user.target
EOF
systemctl daemon-reload
systemctl enable --quiet zeronode
systemctl restart zeronode
sleep 3

say "Done — ZeroNode $NEW_VERSION is running"
systemctl --no-pager --lines=0 status zeronode | head -n 3 || true
PORT="$(as_svc "$APP_DIR/venv/bin/python" -c "
import json, os
from pathlib import Path
try:
    s = json.loads((Path(os.environ['ZERONODE_HOME']) / 'settings.json').read_text())
    print(s.get('web_port', 8765), s.get('web_bind', 'local'))
except Exception:
    print(8765, 'local')" 2>/dev/null || echo "8765 local")"
set -- $PORT
if [ "${2:-local}" = "lan" ]; then
  for ip in $(hostname -I 2>/dev/null); do case "$ip" in *:*) ;; *) echo "  Web interface:  https://$ip:$1   (the browser warns once about the certificate)";; esac; done
else
  echo "  Web interface:  http://127.0.0.1:$1  — this server only (use an SSH tunnel, or  sudo ./install-server.sh --web-setup)"
fi
cat <<EOF

  Log:        journalctl -u zeronode -f
  Update:     unpack the new zeronode-source.zip and run  sudo ./install-server.sh  in it
              (signed updates also install themselves; switch that off in the web interface's settings)
  Settings:   sudo $APP_DIR/install-server.sh --web-setup     (password, port, who can reach it)
  Remove:     sudo $APP_DIR/install-server.sh --uninstall
  Your data:  $DATA_DIR   (back it up; it holds your identity)
EOF
warn_box
