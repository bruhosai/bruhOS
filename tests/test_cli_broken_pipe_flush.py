import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def _run_closed_stdout(*args):
    proc = subprocess.Popen(
        [sys.executable, "-m", "bruhos.cli", *args],
        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    proc.stdout.close()  # reader gone before the child flushes its buffered output
    stderr = proc.stderr.read()
    return proc.wait(), stderr


@pytest.mark.skipif(os.name != "posix", reason="broken-pipe exit semantics are POSIX")
@pytest.mark.parametrize("args", [["skills"], ["--version"], ["--help"]])
def test_buffered_output_to_closed_pipe_exits_141_quietly(args):
    # Small outputs stay in the stdout buffer until interpreter shutdown, where
    # an unhandled BrokenPipeError used to print "Exception ignored" and exit 120.
    rc, stderr = _run_closed_stdout(*args)
    assert rc == 141
    assert stderr == ""


def test_skills_still_prints_normally():
    proc = subprocess.run([sys.executable, "-m", "bruhos.cli", "skills"],
                          cwd=ROOT, capture_output=True, text=True)
    assert proc.returncode == 0
    assert json.loads(proc.stdout)["skills"]
