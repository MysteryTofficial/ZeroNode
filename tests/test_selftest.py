# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 The ZeroNode authors
"""Runs ZeroNode's built-in headless self-test (all checks live in zeronode.py)."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_builtin_selftest(tmp_path: Path) -> None:
    env = dict(os.environ, ZERONODE_HOME=str(tmp_path / "home"))
    result = subprocess.run(
        [sys.executable, str(ROOT / "zeronode.py"), "--selftest", "--skip-network"],
        env=env,
        capture_output=True,
        text=True, encoding="utf-8", errors="replace",
        timeout=1200,
    )
    output = result.stdout + result.stderr
    failures = [line for line in output.splitlines() if "[FAIL]" in line]
    assert result.returncode == 0 and not failures, "\n".join(failures) or output[-4000:]
