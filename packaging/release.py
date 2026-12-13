#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 The ZeroNode authors
"""
Make a signed ZeroNode source release (what the built-in updater installs for people running from source).

    python packaging/release.py --key ~/zeronode-release.pem

writes dist/release/:
    zeronode-source.zip       zeronode.py + zeronode_parts/ + docs/ + LICENSE … (fixed timestamps)
    zeronode-source.zip.sig   Ed25519 signature over "version + file" with your release key
    SHA256SUMS.txt            checksums of everything in dist/ (the apps too, if built)

Then create a GitHub release tagged v<version> and upload all of dist/release/ (and the apps from dist/).
Create the key once with:  python zeronode.py --release-keygen ~/zeronode-release.pem
Keep that key file OFF GitHub and backed up — whoever has it can publish updates for every user.
"""
from __future__ import annotations

import argparse
import getpass
import hashlib
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_zeronode():
    sys.path.insert(0, str(ROOT))
    spec = importlib.util.spec_from_file_location("zeronode_release", ROOT / "zeronode.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["zeronode_release"] = module
    spec.loader.exec_module(module)
    return module


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--key", required=True, help="your release signing key (from --release-keygen)")
    parser.add_argument("--out", default=str(ROOT / "dist" / "release"), help="output folder")
    args = parser.parse_args()

    zn = load_zeronode()
    from cryptography.hazmat.primitives import serialization

    if not zn._is_hex(zn.RELEASE_SIGNING_PUBKEY, 64):
        print("ERROR: RELEASE_SIGNING_PUBKEY in zeronode.py is empty — paste the public key that\n"
              "       --release-keygen printed, so the app can check your signature.", file=sys.stderr)
        return 2
    pem = Path(args.key).expanduser().read_bytes()
    password = getpass.getpass("Release key password: ").encode() if b"ENCRYPTED" in pem else None
    key = serialization.load_pem_private_key(pem, password=password)
    public = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()
    if public != zn.RELEASE_SIGNING_PUBKEY:
        print("ERROR: this key doesn't match RELEASE_SIGNING_PUBKEY in zeronode.py — users' apps would reject it.",
              file=sys.stderr)
        return 2

    out = Path(args.out)
    package = zn.make_source_release(ROOT, out / zn.RELEASE_ASSET_NAME)
    data = package.read_bytes()
    version = zn.release_version_of(data)
    signature = zn.sign_release(key, data, version)
    if not zn.verify_release(data, version, signature):
        print("ERROR: the signature doesn't verify — nothing written.", file=sys.stderr)
        return 2
    (out / (zn.RELEASE_ASSET_NAME + zn.RELEASE_SIG_SUFFIX)).write_text(signature + "\n", encoding="ascii")
    sums = []
    for path in sorted(list(out.glob("*")) + list((ROOT / "dist").glob("ZeroNode*"))):
        if path.is_file() and path.name != "SHA256SUMS.txt":
            sums.append(f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}")
    (out / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="ascii")
    print(f"Release v{version} ready in {out}:")
    for path in sorted(out.iterdir()):
        print(f"  {path.name}")
    print(f"\nNext: on GitHub create a release with the tag v{version} and upload everything above"
          " (and the apps from dist/), or with the GitHub CLI:\n"
          f"  gh release create v{version} {out}/* dist/ZeroNode* --title v{version} --notes-file CHANGELOG.md")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
