#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 The ZeroNode authors
"""
Release keys and signed releases for ZeroNode's updater (the source version, the AppImage and the .exe).

ONCE — make the three release keys (any 2 of them sign a release, so one stolen key can't publish an update and
one lost key doesn't stop you):

    python packaging/release.py --setup

  * laptop key  → a password-protected file (default ~/zeronode-release.pem) — you sign each release with it
  * CI key      → printed once: paste it into GitHub → Settings → Secrets and variables → Actions → New repository
                  secret, name ZERONODE_RELEASE_KEY — GitHub Actions then signs every release it builds
  * paper key   → printed once: write it on paper and keep it somewhere safe (emergency key, never on a computer)
  and writes the three PUBLIC keys into RELEASE_SIGNING_PUBKEYS in zeronode.py (commit and push that).

EACH RELEASE — after `git tag vX.Y.Z && git push origin main vX.Y.Z` and a green "build" run on GitHub (which
built the apps, made zeronode-source.zip and signed everything with the CI key):

    python packaging/release.py --key ~/zeronode-release.pem --release vX.Y.Z

  downloads those files, checks the source package is exactly your code, adds your signature and uploads it.
  Two signatures → every ZeroNode offers the update within a day.

  Lost your laptop?  sign with the paper key instead:  --paper
  No CI key?         sign with two of your keys:       --key ~/zeronode-release.pem --paper

NEW VERSION — set the version and add its changelog entry in one go (then edit the entry's text):

    python packaging/release.py --bump 8.0.3-alpha
    python packaging/release.py --bump 8.0.3-alpha --critical   # required update: older clients are cut off

A KEY WAS LOST OR STOLEN — replace just that one (the other two keep working):

    python packaging/release.py --rotate laptop      (or: ci, paper)

  makes a new key of that kind and puts its public key into zeronode.py in place of the old one. Commit, then make
  a release signed by the two OTHER keys: once people have that version, the old key is worthless.
"""
from __future__ import annotations

import argparse
import getpass
import hashlib
import importlib.util
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP_PATTERNS = ("ZeroNode-*.AppImage", "ZeroNode-windows-*.exe")
CI_KEY_ENV = "ZERONODE_RELEASE_KEY"


def load_zeronode():
    sys.path.insert(0, str(ROOT))
    spec = importlib.util.spec_from_file_location("zeronode_release", ROOT / "zeronode.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["zeronode_release"] = module
    spec.loader.exec_module(module)
    return module


def gh(*args: str) -> None:
    if shutil.which("gh") is None:
        raise SystemExit("ERROR: the GitHub CLI 'gh' is needed (sudo dnf install gh; gh auth login).")
    print("$ gh " + " ".join(args))
    subprocess.run(["gh", *args], check=True)


# -- the paper key: 64 hex characters in groups of 4, plus a 4-character checksum (catches typing mistakes) --------
def paper_code(raw: bytes) -> str:
    text = raw.hex()
    check = hashlib.sha256(b"zeronode-paper-key|" + raw).hexdigest()[:4]
    groups = [text[i:i + 4] for i in range(0, 64, 4)]
    return " ".join(groups[:8]) + "\n" + " ".join(groups[8:]) + "   check: " + check


def _paper_letters(text: str) -> str:
    return re.sub(r"[^0-9a-f]", "", text.lower().replace("check", ""))


def ask_paper_code() -> bytes:
    """Type the paper key in, visibly, over as many lines as you like (e.g. the two lines as written down)."""
    print("Type the paper key from your paper — both lines, then the 4 'check' characters. Spaces don't matter;")
    print("press Enter after each line. (Make sure nobody is watching your screen.)")
    while True:
        letters = ""
        while len(letters) < 68:
            line = input(f"  ({68 - len(letters)} characters to go) > ")
            letters += _paper_letters(line)
        try:
            return parse_paper_code(letters)
        except ValueError as exc:
            print(f"  {exc} — let's start again.")


def parse_paper_code(text: str) -> bytes:
    letters = _paper_letters(text)
    if len(letters) != 68:
        raise ValueError(f"expected 64 + 4 hex characters, got {len(letters)}")
    raw, check = bytes.fromhex(letters[:64]), letters[64:]
    if hashlib.sha256(b"zeronode-paper-key|" + raw).hexdigest()[:4] != check:
        raise ValueError("the checksum doesn't match — a character was mistyped")
    return raw


def setup(zn, key_path: Path) -> int:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    if zn.release_keys():
        print("Release keys are already set in zeronode.py (RELEASE_SIGNING_PUBKEYS). To replace one, see the README\n"
              "section 'Release keys' — replacing them all at once would lock out every installed ZeroNode.")
        return 2
    if key_path.exists():
        print(f"ERROR: {key_path} already exists — refusing to overwrite a key.", file=sys.stderr)
        return 2
    password = getpass.getpass("Password for your laptop key (at least 10 characters): ")
    if len(password) < 10 or getpass.getpass("The same password again: ") != password:
        print("ERROR: too short, or the passwords didn't match.", file=sys.stderr)
        return 2
    keys = {name: Ed25519PrivateKey.generate() for name in ("laptop", "ci", "paper")}

    def raw(key) -> bytes:
        return key.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())

    def public(key) -> str:
        return key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()

    key_path.parent.mkdir(parents=True, exist_ok=True)
    key_path.write_bytes(keys["laptop"].private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                                      serialization.BestAvailableEncryption(password.encode())))
    os.chmod(key_path, 0o600)
    source = (ROOT / "zeronode.py").read_text(encoding="utf-8")
    pinned = ("RELEASE_SIGNING_PUBKEYS: tuple[str, ...] = (\n"
              f'    "{public(keys["laptop"])}",  # laptop key\n'
              f'    "{public(keys["ci"])}",  # GitHub Actions key\n'
              f'    "{public(keys["paper"])}",  # paper key (emergency)\n'
              ")")
    if source.count("RELEASE_SIGNING_PUBKEYS: tuple[str, ...] = ()") != 1:
        print("ERROR: couldn't find the empty RELEASE_SIGNING_PUBKEYS line in zeronode.py.", file=sys.stderr)
        return 2
    (ROOT / "zeronode.py").write_text(source.replace("RELEASE_SIGNING_PUBKEYS: tuple[str, ...] = ()", pinned, 1),
                                      encoding="utf-8")
    bar = "=" * 72
    print(f"\n{bar}\n1) LAPTOP KEY — saved to {key_path} (password-protected). Back this file up too.\n")
    print(f"2) CI KEY — paste this into GitHub → your repository → Settings → Secrets and variables → Actions →\n"
          f"   New repository secret.  Name: {CI_KEY_ENV}   Secret:\n\n   {raw(keys['ci']).hex()}\n")
    print("3) PAPER KEY — write this down on paper NOW (it's not saved anywhere) and keep the paper safe:\n")
    print("   " + paper_code(raw(keys["paper"])).replace("\n", "\n   ") + "\n")
    print(f"The three public keys are now in zeronode.py — commit and push it. Then close this terminal: it shows\n"
          f"the CI and paper keys. Never paste this output anywhere (a chat, an issue, a message).\n{bar}")
    return 0


ROLE_MARKERS = {"laptop": "# laptop key", "ci": "# GitHub Actions key", "paper": "# paper key (emergency)"}


def rotate(zn, role: str, key_path: Path) -> int:
    """Replace one of the three release keys (lost or stolen) with a new one."""
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    source = (ROOT / "zeronode.py").read_text(encoding="utf-8")
    pattern = re.compile(r'"([0-9a-f]{64})",\s*' + re.escape(ROLE_MARKERS[role]))
    found = pattern.search(source)
    if found is None:
        print(f"ERROR: no '{ROLE_MARKERS[role]}' line in RELEASE_SIGNING_PUBKEYS (run --setup first).", file=sys.stderr)
        return 2
    key = Ed25519PrivateKey.generate()
    raw = key.private_bytes(serialization.Encoding.Raw, serialization.PrivateFormat.Raw, serialization.NoEncryption())
    public = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()
    bar = "=" * 72
    if role == "laptop":
        if key_path.exists():
            print(f"ERROR: {key_path} exists — pass another place with --key-file.", file=sys.stderr)
            return 2
        password = getpass.getpass("Password for the new laptop key (at least 10 characters): ")
        if len(password) < 10 or getpass.getpass("The same password again: ") != password:
            print("ERROR: too short, or the passwords didn't match.", file=sys.stderr)
            return 2
        key_path.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                               serialization.BestAvailableEncryption(password.encode())))
        os.chmod(key_path, 0o600)
        shown = f"New laptop key saved to {key_path}."
    elif role == "ci":
        shown = (f"New CI key — in GitHub → Settings → Secrets and variables → Actions, UPDATE the secret {CI_KEY_ENV}"
                 f" to:\n\n   {raw.hex()}")
    else:
        shown = ("New paper key — write it down and destroy the old paper:\n\n   " + paper_code(raw).replace("\n", "\n   ")
                 + "\n\n(Never paste this output anywhere — not into a chat, an issue or a message.)")
    (ROOT / "zeronode.py").write_text(source[:found.start(1)] + public + source[found.end(1):], encoding="utf-8")
    print(f"\n{bar}\n{shown}\n\nzeronode.py now trusts the new {role} key instead of the old one. Next:\n"
          "  1. commit and push zeronode.py\n"
          "  2. make a release as usual, signed by the two OTHER keys (they are still trusted by installed apps)\n"
          f"     — after that release, the old {role} key can't sign anything anyone accepts.\n{bar}")
    return 0


def bump(version: str, critical: bool = False) -> int:
    """Set __version__ in zeronode.py and add a CHANGELOG.md entry for it — the tag must match exactly. --critical
    also sets NETWORK_MIN_VERSION to it: once released, updated nodes stop exchanging data with older clients and
    tell them to update (they install it without asking)."""
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(-[0-9A-Za-z.]+)?", version):
        print("ERROR: give the version like 8.0.3-alpha or 8.1.0 (no 'v').", file=sys.stderr)
        return 2
    source = (ROOT / "zeronode.py").read_text(encoding="utf-8")
    current = re.search(r'^__version__ = "([^"]+)"', source, re.MULTILINE)
    if current is None:
        print("ERROR: no __version__ line in zeronode.py.", file=sys.stderr)
        return 2
    zn_key = load_zeronode().version_key
    if zn_key(version) <= zn_key(current.group(1)):
        print(f"ERROR: {version} isn't newer than the current {current.group(1)}.", file=sys.stderr)
        return 2
    source = source[:current.start(1)] + version + source[current.end(1):]
    if critical:
        floor = re.search(r'^NETWORK_MIN_VERSION = "([^"]*)"', source, re.MULTILINE)
        if floor is None:
            print("ERROR: no NETWORK_MIN_VERSION line in zeronode.py.", file=sys.stderr)
            return 2
        source = source[:floor.start(1)] + version + source[floor.end(1):]
    (ROOT / "zeronode.py").write_text(source, encoding="utf-8")
    changelog = ROOT / "CHANGELOG.md"
    text = changelog.read_text(encoding="utf-8") if changelog.is_file() else "# Changelog\n\n"
    if "\n## Unreleased\n" in text:  # what's been written down since the last release becomes this version
        changelog.write_text(text.replace("\n## Unreleased\n", f"\n## {version}\n", 1), encoding="utf-8")
    else:
        head, _, rest = text.partition("\n## ")
        changelog.write_text(f"{head.rstrip()}\n\n## {version}\n\n- (describe what changed)\n\n## {rest}" if rest else
                             f"{head.rstrip()}\n\n## {version}\n\n- (describe what changed)\n", encoding="utf-8")
    if critical:
        print(f"CRITICAL: NETWORK_MIN_VERSION = {version}. Once this release is out, clients older than {version} are\n"
              "cut off from updated nodes and told to update (they install it without asking). Use it only for fixes\n"
              "the network really needs — and only after the release is signed, as usual.\n")
    print(f"zeronode.py now says {version}, and CHANGELOG.md has a new '## {version}' entry — write what changed there.\n"
          "Then:\n"
          f'  git commit -am "Version {version}" && git push\n'
          f"  git tag v{version} && git push origin v{version}\n"
          "  (wait for the green build + release run on GitHub)\n"
          f"  python packaging/release.py --key <your key file> --release v{version}")
    return 0


def same_package_contents(a: Path, b: Path) -> bool:
    """True when two source zips hold the same files, in the same order, with the same bytes, permissions and dates.
    The zip files themselves can differ: zlib builds compress differently (Fedora's zlib-ng vs Ubuntu's zlib), so
    the package GitHub Actions made and one made here are compared by what's inside, not byte by byte."""
    import zipfile
    try:
        with zipfile.ZipFile(a) as za, zipfile.ZipFile(b) as zb:
            ia, ib = za.infolist(), zb.infolist()
            if [(i.filename, i.external_attr, i.date_time) for i in ia] != \
                    [(i.filename, i.external_attr, i.date_time) for i in ib]:
                return False
            return all(za.read(x) == zb.read(y) for x, y in zip(ia, ib))
    except (OSError, zipfile.BadZipFile):
        return False


def load_keys(zn, args) -> list:
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

    keys = []
    for path in args.key or []:
        pem = Path(path).expanduser().read_bytes()
        password = getpass.getpass(f"Password for {Path(path).name}: ").encode() if b"ENCRYPTED" in pem else None
        keys.append(serialization.load_pem_private_key(pem, password=password))
    if args.paper:
        keys.append(Ed25519PrivateKey.from_private_bytes(ask_paper_code()))
    if args.ci:
        secret = os.environ.get(CI_KEY_ENV, "").strip()
        if not re.fullmatch(r"[0-9a-fA-F]{64}", secret):
            raise SystemExit(f"ERROR: the {CI_KEY_ENV} secret is missing or not 64 hex characters.")
        keys.append(Ed25519PrivateKey.from_private_bytes(bytes.fromhex(secret)))
    pinned = zn.release_keys()
    for key in keys:
        public = key.public_key().public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex()
        if public not in pinned:
            raise SystemExit(f"ERROR: the key {public[:12]}… isn't one of the RELEASE_SIGNING_PUBKEYS in zeronode.py.")
    return keys


def _utf8_output() -> None:
    """Windows prints piped output in cp1252, which can't show "→", emoji … — print UTF-8 everywhere."""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass


def main() -> int:
    _utf8_output()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--setup", action="store_true", help="make the three release keys (once)")
    parser.add_argument("--rotate", choices=sorted(ROLE_MARKERS), help="replace one lost or stolen release key")
    parser.add_argument("--bump", metavar="VERSION", help="set a new version + add its CHANGELOG.md entry")
    parser.add_argument("--critical", action="store_true",
                        help="--bump: make it a required update (older clients are cut off until they update)")
    parser.add_argument("--key", action="append", help="a release key file (can be given more than once)")
    parser.add_argument("--paper", action="store_true", help="also sign with the paper key (you type it in)")
    parser.add_argument("--ci", action="store_true", help=f"GitHub Actions: sign with the {CI_KEY_ENV} secret")
    parser.add_argument("--release", default="", help="the GitHub release tag to sign (e.g. v8.0.1)")
    parser.add_argument("--apps", default="", help="--ci: the folder with the apps CI just built")
    parser.add_argument("--out", default=str(ROOT / "dist" / "release"), help="working folder")
    parser.add_argument("--key-file", default="~/zeronode-release.pem", help="--setup: where to save the laptop key")
    args = parser.parse_args()

    if args.bump:
        return bump(args.bump, args.critical)
    zn = load_zeronode()
    if args.setup:
        return setup(zn, Path(args.key_file).expanduser())
    if args.rotate:
        return rotate(zn, args.rotate, Path(args.key_file).expanduser())
    if not zn.release_keys():
        print("ERROR: no release keys in zeronode.py yet — run:  python packaging/release.py --setup", file=sys.stderr)
        return 2
    keys = load_keys(zn, args)
    if not keys:
        print("ERROR: nothing to sign with — give --key FILE and/or --paper.", file=sys.stderr)
        return 2

    version, tag = zn.__version__, args.release
    if tag and tag.lstrip("v") != version:
        print(f"ERROR: the release {tag} doesn't match __version__ = {version} in zeronode.py.", file=sys.stderr)
        return 2
    repo = f"{zn.GITHUB_OWNER}/{zn.GITHUB_REPO}"
    out = Path(args.out)
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    local_package = zn.make_source_release(ROOT, out / "local" / zn.RELEASE_ASSET_NAME)

    # Collect the files to sign (and any signatures already made, e.g. by CI).
    if args.ci:
        apps = sorted(p for pattern in APP_PATTERNS for p in Path(args.apps).rglob(pattern)) if args.apps else []
        package = shutil.copy2(local_package, out / zn.RELEASE_ASSET_NAME)
        package = Path(package)
    elif tag:
        gh("release", "download", tag, "--repo", repo, "--dir", str(out), "--clobber",
           *[arg for pattern in (*APP_PATTERNS, zn.RELEASE_ASSET_NAME, "*.sig") for arg in ("--pattern", pattern)])
        apps = sorted(p for pattern in APP_PATTERNS for p in out.glob(pattern))
        package = out / zn.RELEASE_ASSET_NAME
        if package.is_file():
            if not same_package_contents(package, local_package):
                print("ERROR: the zeronode-source.zip on GitHub does NOT contain your local code at this version —\n"
                      "       check that your checkout matches the tag (git status / git log). Nothing was signed.",
                      file=sys.stderr)
                return 2
            print("  ✔ the source package on GitHub contains exactly your local code (every file byte-for-byte)")
        else:
            package = Path(shutil.copy2(local_package, package))
    else:
        apps = sorted(p for pattern in APP_PATTERNS for p in (ROOT / "dist").glob(pattern))
        package = Path(shutil.copy2(local_package, out / zn.RELEASE_ASSET_NAME))

    pinned, need = zn.release_keys(), zn.release_threshold()
    short = []
    sig_files = []
    for path in [package, *apps]:
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        sig_path = out / (path.name + zn.RELEASE_SIG_SUFFIX)
        lines = [line for line in (sig_path.read_text(encoding="ascii").splitlines() if sig_path.is_file() else [])
                 if line.strip()]
        for key in keys:
            lines.append(zn.sign_release_line(key, data, version))
        # keep one valid line per key (drop duplicates and anything that doesn't verify)
        kept, seen = [], set()
        for line in lines:
            signer = zn.release_signers(digest, version, line, pinned)
            if signer and not signer & seen:
                kept.append(line)
                seen |= signer
        sig_path.write_text("\n".join(kept) + "\n", encoding="ascii")
        sig_files.append(sig_path)
        state = f"{len(seen)} of {need} signatures"
        print(f"  {path.name}: {state}" + ("" if len(seen) >= need else "  ← needs another key"))
        if len(seen) < need:
            short.append(path.name)
    sums = [f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}" for p in [package, *apps]]
    (out / "SHA256SUMS.txt").write_text("\n".join(sums) + "\n", encoding="ascii")
    uploads = [package, *sig_files, out / "SHA256SUMS.txt"]

    if tag or args.ci:
        target = tag or os.environ.get("GITHUB_REF_NAME", "")
        gh("release", "upload", target, "--repo", os.environ.get("GITHUB_REPOSITORY", repo), "--clobber",
           *[str(p) for p in uploads])
        if short:
            print(f"\nUploaded. Not enough signatures yet for: {', '.join(short)} — nobody is offered this release "
                  "until another key signs it (e.g. you, with --key and --release).")
        else:
            print(f"\nDone: {target} is signed by {need} keys. Every ZeroNode offers it within a day.")
    else:
        print(f"\nSigned files are in {out}. Upload to the GitHub release v{version}:")
        for path in uploads:
            print(f"  {path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
