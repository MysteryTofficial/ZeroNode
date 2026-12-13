#!/bin/sh
# ZeroNode launcher (Linux). The first start sets everything up by itself:
# Python libraries (private env), Tk if missing, Tor (downloaded + signature-verified),
# and upgrades data from older ZeroNode versions.
cd "$(dirname "$0")" || exit 1
for py in python3 python; do
    if command -v "$py" >/dev/null 2>&1; then
        exec "$py" zeronode.py "$@"
    fi
done
echo "Python 3 is not installed. Fedora: sudo dnf install python3   Debian/Ubuntu: sudo apt install python3" >&2
exit 1
