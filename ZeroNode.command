#!/bin/sh
# ZeroNode launcher (macOS: double-click in Finder). The first start sets everything up by itself:
# Python libraries (private env), Tk if missing, Tor (downloaded + signature-verified),
# and upgrades data from older ZeroNode versions.
cd "$(dirname "$0")" || exit 1
for py in python3 python; do
    if command -v "$py" >/dev/null 2>&1; then
        exec "$py" zeronode.py "$@"
    fi
done
echo "Python 3 is not installed. Get it from python.org or: brew install python python-tk" >&2
exit 1
