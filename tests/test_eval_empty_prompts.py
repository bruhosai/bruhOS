"""run_eval(prompts=[]) must run nothing, not silently fall back to the default set."""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.eval.runner import run_eval


def test_empty_prompt_list_runs_no_prompts():
    calls = []

    def make_brain():
        calls.append(1)
        return RulesPlanner()

    report = run_eval(make_brain, prompts=[])
    assert report.results == []
    assert report.summary()["prompts"] == 0
    assert report.completion_rate == 0.0
    assert report.brain == RulesPlanner().name
    # Only the naming call; no brain was built for a prompt that was never requested.
    assert len(calls) == 1


def test_explicit_prompts_still_run():
    report = run_eval(RulesPlanner, prompts=[{"text": "Wave.", "expect": ["success"]}])
    assert len(report.results) == 1
    assert report.results[0].passed


if __name__ == "__main__":
    test_empty_prompt_list_runs_no_prompts()
    test_explicit_prompts_still_run()
    print("2 passed")
