#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 The ZeroNode authors
"""
Build ZeroNode as a standalone app for distribution.

    Linux AppImage:  python packaging/build.py --with-tor --test   ->  dist/ZeroNode-x86_64.AppImage
                                                                     (+ dist/ZeroNode-linux-x86_64.tar.gz)
    Windows .exe:    python packaging/build.py --windows --with-tor --test
                     (on Linux, through Wine)                ->  dist/ZeroNode-windows-x86_64.exe
    Both:            python packaging/build.py --all --with-tor --test
    On Windows:      python packaging/build.py --with-tor --test   ->  the .exe

Needs: Python 3.11+ with Tk, `pip install -r requirements.txt -r packaging/requirements-build.txt`;
for --windows on Linux also Wine (Fedora: sudo dnf install wine). The script sets up its own
Wine prefix in build/wine with the official Windows Python (pinned, SHA-256 checked) — your
normal Wine setup is not touched. CI builds both on their native systems (.github/workflows/build.yml).

--with-tor   downloads the official Tor Expert Bundle for this OS, verifies its signature
             against the pinned Tor Project key, and bundles it (with its licenses), so the
             app needs no download on first start. Without it, the app downloads Tor itself.
--test       runs the built app's self-test (+ the UI smoke test when a display is available).
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import os
import platform
import shutil
import stat
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD = ROOT / "build"
DIST = ROOT / "dist"

# appimagetool 1.9.1 (AppImage/appimagetool), pinned by SHA-256 (matches GitHub's published digests).
APPIMAGETOOL_VERSION = "1.9.1"
APPIMAGETOOL_SHA256 = {
    "x86_64": "ed4ce84f0d9caff66f50bcca6ff6f35aae54ce8135408b3fa33abfc3cb384eb0",
    "aarch64": "f0837e7448a0c1e4e650a93bb3e85802546e60654ef287576f46c71c126a9158",
}

# The AppImage runtime (the small launcher at the start of every AppImage). appimagetool would
# otherwise download an unpinned "continuous" build at build time; we pin release 20251108 by
# SHA-256 (matches GitHub's published digests) and pass it with --runtime-file.
APPIMAGE_RUNTIME_RELEASE = "20251108"
APPIMAGE_RUNTIME_SHA256 = {
    "x86_64": "2fca8b443c92510f1483a883f60061ad09b46b978b2631c807cd873a47ec260d",
    "aarch64": "00cbdfcf917cc6c0ff6d3347d59e0ca1f7f45a6df1a428a0d6d8a78664d87444",
}

# Packages that are never part of ZeroNode but get pulled in when they happen to be installed
# (optional imports in dependencies). Excluding them keeps the app small and portable.
EXCLUDED_MODULES = ("numpy", "gi", "pygame", "matplotlib", "scipy", "pandas", "IPython", "pytest")

# Windows Python used to build the .exe under Wine (python.org installer, includes Tk), pinned by
# SHA-256 (matches python.org's published sha256_sum for this file).
WIN_PYTHON_VERSION = "3.13.17"
WIN_PYTHON_SHA256 = "5da012101ba2e17113a9a1cd901e9ce1441086f2b7ecb5de06ec94163899a190"
WIN_PYTHON_DIR = "Python313"

DESKTOP_ENTRY = """[Desktop Entry]
Type=Application
Name=ZeroNode
GenericName=Private P2P file sharing
Comment=Private, serverless peer-to-peer file sharing and groups over Tor
Exec=ZeroNode %U
Icon=zeronode
Terminal=false
Categories=Network;FileTransfer;P2P;
StartupWMClass=ZeroNode
"""

APPRUN = """#!/bin/sh
# AppImage entry point: run the bundled ZeroNode (PyInstaller one-folder build).
HERE="$(dirname "$(readlink -f "$0")")"
exec "$HERE/usr/lib/zeronode/ZeroNode" "$@"
"""


def log(message: str) -> None:
    print(f"[build] {message}", flush=True)


def load_zeronode():
    """Import zeronode.py as a module (for the icon renderer and version)."""
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))  # zeronode.py imports its zeronode_parts package from next to it
    spec = importlib.util.spec_from_file_location("zeronode_build", ROOT / "zeronode.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules["zeronode_build"] = module
    spec.loader.exec_module(module)
    return module


def arch() -> str:
    machine = platform.machine().lower()
    return {"amd64": "x86_64", "x86_64": "x86_64", "arm64": "aarch64", "aarch64": "aarch64"}.get(machine, machine)


def run(cmd: list[str], **kwargs) -> None:
    log("$ " + " ".join(str(c) for c in cmd))
    subprocess.run([str(c) for c in cmd], check=True, **kwargs)


def check_clean_environment(allowed: bool) -> None:
    """Build from a virtual environment: system/user site-packages leak unrelated libraries into the app."""
    if allowed or sys.prefix != sys.base_prefix:
        return
    sys.exit(
        "Please build inside a virtual environment, so only ZeroNode's own libraries end up in the app:\n"
        "  python3 -m venv .venv-build && . .venv-build/bin/activate\n"
        "  pip install -r requirements.txt -r packaging/requirements-build.txt\n"
        "  python packaging/build.py --all --with-tor --test\n"
        "(--allow-system-python skips this check, e.g. on a clean CI machine.)"
    )


def check_prerequisites(gui_required: bool) -> None:
    if importlib.util.find_spec("PyInstaller") is None:
        sys.exit("PyInstaller is missing: pip install -r packaging/requirements-build.txt")
    for module in ("cryptography", "blake3", "tkinterweb", "PIL"):
        if importlib.util.find_spec(module) is None:
            sys.exit(f"{module} is missing: pip install -r requirements.txt")
    if gui_required and importlib.util.find_spec("tkinter") is None:
        sys.exit("This Python has no Tk (tkinter): the app would have no window. "
                 "Install Tk (Fedora: python3-tkinter, Debian: python3-tk) or build with --allow-no-tk for a test build.")


def prepare_tor(zn, given: Path | None = None) -> Path | None:
    if given is not None:
        manifest = zn.read_bundle_manifest(given)
        if manifest.get("platform") != zn.tor_bundle_platform():
            sys.exit(f"--tor-dir {given} is for {manifest.get('platform')}, not {zn.tor_bundle_platform()}")
        log(f"Using Tor {manifest.get('version')} ({manifest.get('platform')}) from {given}")
        return given
    target = BUILD / f"tor-bundle-{zn.tor_bundle_platform()}"
    manifest = zn.read_bundle_manifest(target)
    if (target / "tor" / zn.tor_binary_name()).is_file() and manifest.get("platform") == zn.tor_bundle_platform():
        log(f"Using cached Tor {manifest.get('version')} ({manifest.get('platform')})")
        return target
    log("Downloading + verifying the official Tor Expert Bundle …")
    run([sys.executable, ROOT / "zeronode.py", "--install-tor", "--tor-dir", target])
    return target


def platform_build_dir() -> Path:
    return BUILD / ("windows" if sys.platform.startswith("win") else sys.platform)


def pyinstaller(zn, onefile: bool, tor: Path | None) -> Path:
    BUILD.mkdir(exist_ok=True)
    work = platform_build_dir()
    work.mkdir(parents=True, exist_ok=True)
    icon_png, icon_ico = BUILD / "zeronode.png", BUILD / "zeronode.ico"
    icon_png.write_bytes(zn.render_icon_png(256))
    icon_ico.write_bytes(zn.render_icon_ico())
    sep = os.pathsep
    cmd = [
        sys.executable, "-m", "PyInstaller", ROOT / "zeronode.py",
        "--name", "ZeroNode", "--noconfirm", "--clean", "--windowed",
        "--distpath", work / "pyinstaller-dist", "--workpath", work / "pyinstaller-work", "--specpath", work,
        "--icon", icon_ico if sys.platform.startswith("win") else icon_png,
        "--collect-all", "tkinterweb",
        "--add-data", f"{ROOT / 'README.md'}{sep}.",
        "--add-data", f"{ROOT / 'docs'}{sep}docs",
        "--onefile" if onefile else "--onedir",
    ]
    for module in EXCLUDED_MODULES:
        cmd += ["--exclude-module", module]
    if importlib.util.find_spec("tkinterweb_tkhtml") is not None:
        cmd += ["--collect-all", "tkinterweb_tkhtml"]
    if sys.platform == "win32" and importlib.util.find_spec("pystray") is not None:
        cmd += ["--collect-submodules", "pystray"]  # tray icon (Windows only; picks its backend at run time)
    if importlib.util.find_spec("certifi") is not None:
        cmd += ["--collect-data", "certifi"]  # trusted HTTPS authorities (a Linux app can't rely on one system path)
    if sys.platform == "win32" and importlib.util.find_spec("webview") is not None:
        cmd += ["--collect-all", "webview"]  # the new interface's window (Edge WebView2 + its .NET bridge)
    if importlib.util.find_spec("tkinterdnd2") is not None:
        cmd += ["--collect-all", "tkinterdnd2"]  # drag & drop (the tkdnd Tcl extension for each system)
    for notice in ("LICENSE", "THIRD_PARTY_NOTICES.md"):  # the GPL text and third-party licenses travel with the app
        if (ROOT / notice).is_file():
            cmd += ["--add-data", f"{ROOT / notice}{sep}."]
    if tor is not None:
        cmd += ["--add-data", f"{tor}{sep}tor-bundle"]  # includes tor-bundle/docs (Tor's licenses)
    run(cmd, cwd=work)
    out = work / "pyinstaller-dist" / ("ZeroNode.exe" if onefile and sys.platform.startswith("win") else "ZeroNode")
    if not out.exists():
        sys.exit(f"PyInstaller output missing: {out}")
    return out


def fetch_appimagetool() -> Path:
    machine = arch()
    if machine not in APPIMAGETOOL_SHA256:
        sys.exit(f"No pinned appimagetool for {machine}")
    tool = BUILD / f"appimagetool-{APPIMAGETOOL_VERSION}-{machine}.AppImage"
    if not tool.exists():
        url = (f"https://github.com/AppImage/appimagetool/releases/download/{APPIMAGETOOL_VERSION}/"
               f"appimagetool-{machine}.AppImage")
        log(f"Downloading {url}")
        with urllib.request.urlopen(url, timeout=300) as response:  # noqa: S310 - pinned https URL + hash
            data = response.read()
        digest = hashlib.sha256(data).hexdigest()
        if digest != APPIMAGETOOL_SHA256[machine]:
            sys.exit(f"appimagetool checksum mismatch ({digest}) — refusing to use it")
        tool.write_bytes(data)
    tool.chmod(tool.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return tool


# --- Windows .exe on Linux through Wine --------------------------------------------------------


def _wine_env() -> dict[str, str]:
    return dict(
        os.environ,
        WINEPREFIX=str(BUILD / "wine"),     # private prefix: your own ~/.wine is never touched
        WINEARCH="win64",
        WINEDEBUG="-all",
        WINEDLLOVERRIDES="mscoree,mshtml=",  # no Mono/Gecko install prompts
    )


def _winpath(path: Path) -> str:
    """Linux path -> the same file as Windows programs under Wine see it (Z: is mapped to /)."""
    return "Z:" + str(path.resolve()).replace("/", "\\")


def _find_wine() -> str:
    for name in ("wine", "wine64"):
        found = shutil.which(name)
        if found:
            return found
    sys.exit(
        "Building the Windows .exe on Linux needs Wine:\n"
        "  Fedora: sudo dnf install wine      Debian/Ubuntu: sudo apt install wine\n"
        "  Arch:   sudo pacman -S wine        (or build on Windows / with the CI workflow)"
    )


def _download_verified(url: str, sha256: str, target: Path) -> Path:
    if target.is_file() and hashlib.sha256(target.read_bytes()).hexdigest() == sha256:
        return target
    log(f"Downloading {url}")
    with urllib.request.urlopen(url, timeout=600) as response:  # noqa: S310 - pinned https URL + hash
        data = response.read()
    digest = hashlib.sha256(data).hexdigest()
    if digest != sha256:
        sys.exit(f"Checksum mismatch for {url} ({digest}) — refusing to use it")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return target


def _windows_python(wine: str, env: dict[str, str]) -> list[str]:
    """The official Windows Python inside our Wine prefix (installed once, silently)."""
    python = BUILD / "wine" / "drive_c" / WIN_PYTHON_DIR / "python.exe"
    if not python.is_file():
        installer = _download_verified(
            f"https://www.python.org/ftp/python/{WIN_PYTHON_VERSION}/python-{WIN_PYTHON_VERSION}-amd64.exe",
            WIN_PYTHON_SHA256, BUILD / "cache" / f"python-{WIN_PYTHON_VERSION}-amd64.exe",
        )
        log("Setting up a private Wine prefix (build/wine) …")
        run([wine, "wineboot", "--init"], env=env)
        log(f"Installing Windows Python {WIN_PYTHON_VERSION} into it (silent, takes a minute) …")
        run([wine, installer, "/quiet", "InstallAllUsers=0", f"TargetDir=C:\\{WIN_PYTHON_DIR}", "PrependPath=0",
             "Include_tcltk=1", "Include_pip=1", "Include_launcher=0", "Include_test=0", "Include_doc=0",
             "Shortcuts=0", "AssociateFiles=0"], env=env)
        if not python.is_file():
            sys.exit("The Windows Python installer did not finish under Wine (check `wine --version`; Wine 8+ "
                     "is needed). Alternatively build the .exe on Windows or with the CI workflow.")
    return [wine, str(python)]


def build_windows_on_linux(zn, args: argparse.Namespace) -> Path:
    wine = _find_wine()
    env = _wine_env()
    python = _windows_python(wine, env)
    requirements = [ROOT / "requirements.txt", ROOT / "packaging" / "requirements-build.txt"]
    stamp = BUILD / "wine" / ".zeronode-requirements"
    wanted = hashlib.sha256(b"".join(r.read_bytes() for r in requirements)).hexdigest()
    if not stamp.is_file() or stamp.read_text(encoding="utf-8") != wanted:
        log("Installing the build requirements into the Windows Python …")
        run(python + ["-m", "pip", "install", "--disable-pip-version-check", "--no-warn-script-location", "-q",
                      *[arg for r in requirements for arg in ("-r", _winpath(r))]], env=env)
        stamp.write_text(wanted, encoding="utf-8")
    cmd = python + [_winpath(ROOT / "packaging" / "build.py"), "--allow-system-python"]  # private, clean Python
    if args.with_tor:
        # Download + verify the Windows Tor bundle natively (faster and more reliable than under Wine).
        target = BUILD / "tor-bundle-windows-x86_64"
        manifest = zn.read_bundle_manifest(target)
        if manifest.get("platform") != "windows-x86_64" or not (target / "tor" / "tor.exe").is_file():
            log("Downloading + verifying the official Tor Expert Bundle for Windows …")
            zn.install_tor_bundle(target, lambda m: log(f"  {m}"), platform_tag="windows-x86_64")
        cmd += ["--tor-dir", _winpath(target)]
    if args.test:
        cmd.append("--test")
    log("Building the Windows app with PyInstaller under Wine …")
    run(cmd, env=env)
    out = DIST / "ZeroNode-windows-x86_64.exe"
    if not out.is_file():
        sys.exit("The Wine build finished without producing the .exe")
    if args.test:
        log("Note: the .exe was tested under Wine — still give it a run on real Windows before release.")
    return out


def fetch_appimage_runtime() -> Path:
    machine = arch()
    if machine not in APPIMAGE_RUNTIME_SHA256:
        sys.exit(f"No pinned AppImage runtime for {machine}")
    return _download_verified(
        f"https://github.com/AppImage/type2-runtime/releases/download/{APPIMAGE_RUNTIME_RELEASE}/runtime-{machine}",
        APPIMAGE_RUNTIME_SHA256[machine], BUILD / "cache" / f"appimage-runtime-{APPIMAGE_RUNTIME_RELEASE}-{machine}",
    )


def build_appimage(folder: Path, version: str) -> Path:
    appdir = BUILD / "ZeroNode.AppDir"
    shutil.rmtree(appdir, ignore_errors=True)
    shutil.copytree(folder, appdir / "usr" / "lib" / "zeronode", symlinks=True)
    # Tor and its helpers must stay executable inside the read-only image.
    for program in (appdir / "usr" / "lib" / "zeronode").rglob("*"):
        if program.is_file() and (program.parent.name in ("tor", "pluggable_transports")) and not program.suffix:
            program.chmod(program.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    (appdir / "AppRun").write_text(APPRUN, encoding="utf-8")
    (appdir / "AppRun").chmod(0o755)
    (appdir / "zeronode.desktop").write_text(DESKTOP_ENTRY, encoding="utf-8")
    icons = appdir / "usr" / "share" / "icons" / "hicolor" / "256x256" / "apps"
    icons.mkdir(parents=True)
    shutil.copy(BUILD / "zeronode.png", icons / "zeronode.png")
    shutil.copy(BUILD / "zeronode.png", appdir / "zeronode.png")
    (appdir / ".DirIcon").symlink_to("zeronode.png")
    DIST.mkdir(exist_ok=True)
    out = DIST / f"ZeroNode-{arch()}.AppImage"
    out.unlink(missing_ok=True)
    env = dict(os.environ, ARCH=arch(), APPIMAGE_EXTRACT_AND_RUN="1", VERSION=version)
    run([fetch_appimagetool(), "--no-appstream", "--runtime-file", fetch_appimage_runtime(), appdir, out], env=env)
    return out


def package_linux_folder(folder: Path) -> Path:
    out = DIST / f"ZeroNode-linux-{arch()}.tar.gz"
    with tarfile.open(out, "w:gz") as tar:
        tar.add(folder, arcname="ZeroNode")
    return out


def test_artifact(artifact: Path, gui_test: bool, gui_target: "Path | None" = None) -> None:
    test_home = platform_build_dir() / "test-home"
    shutil.rmtree(test_home, ignore_errors=True)

    def env_for(run_name: str) -> dict[str, str]:
        # Without FUSE an AppImage unpacks itself to $TMPDIR/appimage_extracted_<hash> and deletes it on exit — the
        # same name for every run. Two runs right after each other could meet a folder still being deleted (exit
        # 127, no message). Each run gets its own temporary folder.
        tmp = test_home / f"tmp-{run_name}"
        tmp.mkdir(parents=True, exist_ok=True)
        return dict(os.environ, ZERONODE_HOME=str(test_home), APPIMAGE_EXTRACT_AND_RUN="1", TMPDIR=str(tmp))

    try:
        log(f"Self-test of {artifact.name} …")
        run([artifact, "--selftest", "--skip-network"], env=env_for("selftest"))
        if gui_test:
            # The AppImage: its self-test above proves the packaging; the window test runs on the very same files
            # unpacked (its AppDir). Without FUSE (as in CI) an AppImage unpacks itself on every start, and that
            # sometimes ended a GUI run with exit 127 and no message — not something ZeroNode itself does.
            target = gui_target or artifact
            log(f"UI smoke test of {target.name if gui_target is None else artifact.name + ' (its unpacked AppDir)'} …")
            # On CI's virtual screen (Xvfb) the packaged Linux app's window test crashes inside the native Tk/web-view
            # libraries, in Tk's own drawing loop, on a different page each run — while the very same test from source
            # (selftest.yml, also Xvfb) passes and the AppImage runs normally on real desktops. So for the Linux
            # package a CRASH is only a warning. A test FAILURE (exit 1: something in ZeroNode itself broke) always
            # fails the build, and on Windows everything stays strict.
            cmd = [str(target), "--ui-smoke"]
            log("$ " + " ".join(cmd))
            code = subprocess.run(cmd, env=env_for("ui-smoke")).returncode
            crashed = code < 0 or code in (127, 134, 139)  # a signal (SIGSEGV/SIGABRT), directly or via a shell
            if code != 0 and crashed and sys.platform.startswith("linux"):
                print(f"::warning::The packaged Linux window test crashed on the virtual screen (exit {code}) — "
                      "known CI-only problem in the native Tk libraries; not counted as a failure. The same test "
                      "from source must pass (selftest.yml).", flush=True)
            elif code != 0:
                raise subprocess.CalledProcessError(code, cmd)
    finally:
        app_log = test_home / "zeronode.log"  # the windowed .exe has no console: it logs here
        if app_log.is_file():
            text = app_log.read_text(encoding="utf-8", errors="replace")
            failed = [line for line in text.splitlines() if "[FAIL]" in line or "Traceback" in line or "Error" in line]
            if failed:  # first, so the reason is never cut off
                print("---- failed checks / errors in the app's log ----\n" + "\n".join(failed[:60]), flush=True)
            print("---- end of the app's log ----\n" + text[-20000:], flush=True)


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
    parser.add_argument("--with-tor", action="store_true", help="bundle the verified Tor Expert Bundle")
    parser.add_argument("--test", action="store_true", help="run the built app's self-test (+ UI smoke test if a display exists)")
    parser.add_argument("--no-appimage", action="store_true", help="Linux: only build the folder/tar.gz")
    parser.add_argument("--allow-no-tk", action="store_true", help="test builds only: allow a Python without Tk")
    parser.add_argument("--windows", action="store_true", help="on Linux: build only the Windows .exe (through Wine)")
    parser.add_argument("--all", action="store_true", help="on Linux: build the AppImage and the Windows .exe")
    parser.add_argument("--tor-dir", type=Path, default=None, help=argparse.SUPPRESS)  # bundle prepared by the caller
    parser.add_argument("--allow-system-python", action="store_true",
                        help="build without a virtual environment (only on a clean machine, e.g. CI)")
    args = parser.parse_args()

    if (args.windows or args.all) and not sys.platform.startswith("linux"):
        sys.exit("--windows/--all are for Linux hosts (on Windows, just run the script without them)")
    check_clean_environment(args.allow_system_python)
    zn = load_zeronode()
    version = zn.__version__
    if args.windows:
        build_windows_on_linux(zn, args)
        return _list_dist()
    check_prerequisites(gui_required=not args.allow_no_tk)
    log(f"ZeroNode {version} for {sys.platform}/{arch()}")
    tor = prepare_tor(zn, args.tor_dir) if (args.with_tor or args.tor_dir) else None
    DIST.mkdir(exist_ok=True)
    has_display = sys.platform.startswith("win") or bool(os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"))
    gui_test = args.test and has_display and importlib.util.find_spec("tkinter") is not None

    if sys.platform.startswith("win"):
        exe = pyinstaller(zn, onefile=True, tor=tor)
        out = DIST / f"ZeroNode-windows-{arch()}.exe"
        shutil.copy(exe, out)
        log(f"Built {out} ({out.stat().st_size / 1048576:.1f} MB)")
        if args.test:
            test_artifact(out, gui_test)
    elif sys.platform.startswith("linux"):
        folder = pyinstaller(zn, onefile=False, tor=tor)
        tarball = package_linux_folder(folder)
        log(f"Built {tarball} ({tarball.stat().st_size / 1048576:.1f} MB)")
        if not args.no_appimage:
            image = build_appimage(folder, version)
            log(f"Built {image} ({image.stat().st_size / 1048576:.1f} MB)")
            if args.test:
                test_artifact(image, gui_test, gui_target=BUILD / "ZeroNode.AppDir" / "AppRun")
        elif args.test:
            test_artifact(folder / "ZeroNode", gui_test)
    else:
        folder = pyinstaller(zn, onefile=False, tor=tor)
        log(f"Built {folder} (macOS packaging is not set up yet; run it from there)")
        if args.test:
            test_artifact(folder / "ZeroNode", gui_test)
    if args.all:
        build_windows_on_linux(zn, args)
    return _list_dist()


def _list_dist() -> int:
    for item in sorted(DIST.iterdir()):
        if item.is_file():
            log(f"  {item.name}  ({item.stat().st_size / 1048576:.1f} MB)  sha256={hashlib.sha256(item.read_bytes()).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
