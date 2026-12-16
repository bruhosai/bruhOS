import signal
import subprocess
import sys
import textwrap

import pytest


@pytest.mark.parametrize("signame", ["SIGUSR1", "SIGUSR2"])
def test_sigusr_during_run_stops_flushes_closes_and_returns_128_plus_signum(
    tmp_path, signame
):
    if not hasattr(signal, signame):
        pytest.skip(f"{signame} not supported on this platform")
    marker = tmp_path / "cleanup.txt"
    script = textwrap.dedent(
        f"""
        import argparse, os, signal, time
        import bruhos.cli as cli
        import bruhos.runtime as runtime_mod
        import bruhos.trace as trace_mod

        marker = {str(marker)!r}
        sig = getattr(signal, {signame!r})
        def mark(name):
            with open(marker, "a") as f:
                f.write(name + "\\n")

        class Body:
            def close(self):
                mark("close")

        class Sinks:
            receipts = []
            def flush(self, timeout):
                mark("flush")

        class Runtime:
            def __init__(self, body, brain, sinks):
                pass
            def run(self, instruction):
                os.kill(os.getpid(), sig)
                time.sleep(5)
                raise AssertionError("signal was not handled")
            def stop(self):
                mark("stop")

        cli._body = lambda *a, **k: Body()
        cli._brain = lambda *a, **k: object()
        runtime_mod.Runtime = Runtime
        trace_mod.LocalSink = lambda root: object()
        trace_mod.SinkDispatcher = lambda sinks: Sinks()

        previous = {{s: signal.getsignal(s) for s in (signal.SIGUSR1, signal.SIGUSR2)}}
        args = argparse.Namespace(
            config=None, body="sim", brain=None, traces=None,
            fall_prob=0.0, seed=0, instruction="wave",
        )
        rc = cli.cmd_run(args)
        assert rc == 128 + int(sig), rc
        for s, prev in previous.items():
            assert signal.getsignal(s) is prev
        print("ok")
        """
    )
    proc = subprocess.run(
        [sys.executable, "-c", script],
        capture_output=True, text=True, timeout=30,
    )
    assert proc.returncode == 0, (proc.returncode, proc.stdout, proc.stderr)
    assert proc.stdout.strip() == "ok"
    assert marker.read_text().splitlines() == ["stop", "flush", "close"]
