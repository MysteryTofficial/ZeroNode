# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 The ZeroNode authors
"""Fuzz the protocol handlers of a real (loopback) node with malformed messages: nothing may crash."""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_fuzz_protocol_handlers(tmp_path):
    env = {**os.environ, "ZERONODE_HOME": str(tmp_path / "fuzz-home"), "ZERONODE_NO_AUTO_SETUP": "1", "PYTHONUNBUFFERED": "1"}
    result = subprocess.run([sys.executable, str(ROOT / "zeronode.py"), "--fuzz", "8000", "--fuzz-seed", "7"],
                            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600, env=env)
    output = result.stdout + result.stderr
    assert result.returncode == 0, output[-6000:]
    assert "[CRASH]" not in output and "[TASK]" not in output, output[-6000:]
