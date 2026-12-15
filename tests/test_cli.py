"""The CLI prints brain- and trace-supplied strings; they must not drive the terminal."""

import argparse

import bruhos.cli as cli
from bruhos.schemas import Episode, SkillCall
from bruhos.trace import TraceWriter

ESC = "\x1b"
PAYLOAD = f"red{ESC}[2J{ESC}[HFAKE SUCCESS"


class EvilBrain:
    name = "evil"
    version = "0"

    def plan(self, instruction, obs, catalog):
        return [SkillCall("walk_toward", {"target": PAYLOAD})]

    def replan(self, instruction, obs, catalog, history):
        return []


def test_run_escapes_control_characters_from_the_brain(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(cli, "_brain", lambda name, cfg: EvilBrain())
    args = argparse.Namespace(instruction="walk", body="sim", brain="evil", config=None,
                              traces=str(tmp_path), fall_prob=0.0, seed=0)
    assert cli.cmd_run(args) == 1
    out = capsys.readouterr().out
    assert ESC not in out
    assert "\\x1b" in out  # the payload stays visible, just inert


def test_eval_escapes_control_characters_in_the_end_reason(monkeypatch, capsys):
    from bruhos.eval import EvalReport, PromptResult

    report = EvalReport(brain="evil", fall_prob=0.0, seed=0, results=[
        PromptResult(text="Walk.", passed=False, end_reason=f"failed: {PAYLOAD}",
                     plan=["walk_toward"], falls=0, recovered=0, failed_checks=["success"]),
    ])
    monkeypatch.setattr("bruhos.eval.run_eval", lambda *a, **kw: report)
    args = argparse.Namespace(brain=None, config=None, fall_prob=0.0, seed=0)
    cli.cmd_eval(args)
    out = capsys.readouterr().out
    assert ESC not in out
    assert "\\x1b" in out


def test_verify_escapes_control_characters_in_the_trace_root(tmp_path, capsys):
    ep = Episode(episode_id="ep1", instruction="wave", brain="rules", body="sim",
                 started_at=0.0, trace_root=f"abc{ESC}[31mRED")
    TraceWriter(tmp_path).write(ep)
    args = argparse.Namespace(path=str(tmp_path / "ep1"))
    assert cli.cmd_verify(args) == 2
    out = capsys.readouterr().out
    assert ESC not in out
    assert "\\x1b" in out
