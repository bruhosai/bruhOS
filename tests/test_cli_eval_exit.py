"""``bruhos eval`` must exit non-zero when prompts fail.

On base, ``bruhos eval --fall-prob 1`` printed 13 FAIL lines (7/20 passed)
but exited 0, so scripts/CI could not detect a failing eval — unlike
``run`` (1 on failure) and ``verify`` (2 on tamper).
"""

import bruhos.eval
from bruhos.cli import main
from bruhos.eval import EvalReport, PromptResult


def _report(passed):
    results = [
        PromptResult(text=f"prompt {i}", passed=p, end_reason="done",
                     plan=[], falls=0, recovered=0,
                     failed_checks=[] if p else ["success"])
        for i, p in enumerate(passed)
    ]
    return EvalReport(brain="rules", fall_prob=0.0, seed=0, results=results)


def test_eval_exits_nonzero_when_any_prompt_fails(monkeypatch, capsys):
    monkeypatch.setattr(bruhos.eval, "run_eval",
                        lambda make_brain, fall_prob, seed: _report([True, False]))
    assert main(["eval"]) == 1
    assert "FAIL" in capsys.readouterr().out


def test_eval_exits_zero_when_all_prompts_pass(monkeypatch):
    monkeypatch.setattr(bruhos.eval, "run_eval",
                        lambda make_brain, fall_prob, seed: _report([True, True]))
    assert main(["eval"]) == 0
