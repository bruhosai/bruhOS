from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.eval import run_eval


def test_run_eval_builds_one_brain_per_prompt_and_no_more():
    calls = []

    def factory():
        calls.append(1)
        return RulesPlanner()

    prompts = [
        {"text": "Wave hello.", "expect": ["event:wave"]},
        {"text": "Stop.", "expect": ["stopped"]},
    ]
    report = run_eval(factory, prompts=prompts)

    assert len(calls) == len(prompts)
    assert report.brain == "rules"
    assert report.completion_rate == 1.0
