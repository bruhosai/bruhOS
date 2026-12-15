"""`bruhos run` must not report success when the episode trace was not saved."""
import bruhos.cli
from bruhos.cli import main
def test_run_fails_when_the_trace_cannot_be_written(tmp_path, capsys):
    traces = tmp_path / "traces"
    traces.write_text("not a directory")
    assert main(["run", "Wave hello.", "--traces", str(traces)]) == 1
    assert "trace was not saved" in capsys.readouterr().err
def test_run_fails_when_the_sink_does_not_finish_in_time(tmp_path, monkeypatch, capsys):
    class SlowDispatcher:
        def __init__(self, sinks):
            self.receipts = []
        def submit(self, ep):
            pass
        def flush(self, timeout=None):
            return False
    monkeypatch.setattr(bruhos.cli, "SinkDispatcher", SlowDispatcher)
    assert main(["run", "Wave hello.", "--traces", str(tmp_path)]) == 1
    assert "trace was not saved" in capsys.readouterr().err
def test_run_succeeds_when_the_trace_is_saved(tmp_path):
    assert main(["run", "Wave hello.", "--traces", str(tmp_path)]) == 0
    assert len(list(tmp_path.glob("*/episode.json"))) == 1
