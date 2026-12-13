# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 The ZeroNode authors
"""End-to-end: three real headless ZeroNode nodes test every feature over loopback (no Tor)."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_live_end_to_end(tmp_path):
    env = {**os.environ, "ZERONODE_HOME": str(tmp_path / "driver"), "ZERONODE_NO_AUTO_SETUP": "1",
           "PYTHONUNBUFFERED": "1"}
    result = subprocess.run(
        [sys.executable, str(ROOT / "zeronode.py"), "--live-test"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900, env=env,
    )
    output = result.stdout + result.stderr
    assert result.returncode == 0, output[-6000:]
    assert "[FAIL]" not in output, output[-6000:]
