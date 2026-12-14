"""`bruhos run` must report the episode even when body cleanup fails."""
from bruhos import cli
from bruhos.sim.kinematic import SimBody


class BadCloseBody(SimBody):
    def close(self):
        raise RuntimeError("camera release failed")


def test_run_reports_episode_when_body_close_raises(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(cli, "_body", lambda name, cfg, fall_prob, seed: BadCloseBody())
    rc = cli.main(["run", "Wave hello.", "--traces", str(tmp_path)])
    out, err = capsys.readouterr()
    assert rc == 0
    assert '"success": true' in out
    assert "warning: body close failed: camera release failed" in err
