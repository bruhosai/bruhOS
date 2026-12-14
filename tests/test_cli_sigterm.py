"""SIGTERM (service stop) during `bruhos run` must halt the body and close it,
not kill the process mid-motion with the trace unflushed."""

import os
import signal
import subprocess
import sys
import textwrap
import time

CHILD = textwrap.dedent(
    """
    import argparse
    import os
    import signal
    import sys
    import time

    import bruhos.runtime as rtmod
    import bruhos.trace as tracemod
    from bruhos import cli

    tmp, mode = sys.argv[1], sys.argv[2]


    def mark(name):
        open(os.path.join(tmp, name), "w").write(name)


    class Body:
        name = "sim"

        def close(self):
            mark("closed")


    class Episode:
        steps = []
        episode_id = "ep"
        success = True
        end_reason = "completed"
        falls = 0
        recoveries = 0
        trace_root = "0" * 64


    class Runtime:
        def __init__(self, *args):
            pass

        def stop(self):
            mark("stopped")

        def run(self, instruction):
            mark("ready")
            if mode == "run":
                time.sleep(30)
            return Episode()


    class Dispatcher:
        receipts = []

        def __init__(self, sinks):
            pass

        def flush(self, timeout=None):
            if mode == "flush":
                os.kill(os.getpid(), signal.SIGTERM)
            return True


    rtmod.Runtime = Runtime
    tracemod.SinkDispatcher = Dispatcher
    cli._body = lambda *a: Body()
    cli._brain = lambda *a: object()
    args = argparse.Namespace(config=None, body="sim", brain=None, fall_prob=0.0,
                              seed=0, traces=os.path.join(tmp, "traces"),
                              instruction="Wave.")
    sys.exit(cli.cmd_run(args))
    """
)


def _run_child(tmp_path, mode):
    script = tmp_path / "child.py"
    script.write_text(CHILD)
    proc = subprocess.Popen(
        [sys.executable, str(script), str(tmp_path), mode],
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
        env={**os.environ},
    )
    try:
        for _ in range(200):
            if (tmp_path / "ready").exists() or proc.poll() is not None:
                break
            time.sleep(0.05)
        if mode == "run":
            proc.send_signal(signal.SIGTERM)
        out, _ = proc.communicate(timeout=10)
    finally:
        if proc.poll() is None:
            proc.kill()
    return proc.returncode, out


def test_sigterm_during_run_halts_and_closes_body(tmp_path):
    rc, out = _run_child(tmp_path, "run")
    assert (tmp_path / "stopped").exists(), out
    assert (tmp_path / "closed").exists(), out
    assert rc == 143, out


def test_sigterm_during_flush_still_closes_body(tmp_path):
    rc, out = _run_child(tmp_path, "flush")
    assert (tmp_path / "closed").exists(), out
    assert rc == 143, out
