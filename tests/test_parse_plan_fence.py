"""Regression tests for parse_plan() stripping uppercase ```JSON and whitespace-padded markdown fences."""

from bruhos.brain.base import parse_plan


def test_parse_plan_strips_uppercase_json_and_whitespace_padded_fences():
    samples = [
        '```JSON\n{"plan": [{"skill": "wave", "args": {}}]}\n```',
        '  ```json\n{"plan": [{"skill": "wave", "args": {}}]}\n```',
        '\n  ```JSON\n{"plan": [{"skill": "wave", "args": {}}]}\n```  \n',
    ]
    for s in samples:
        plan = parse_plan(s)
        assert len(plan) == 1 and plan[0].skill == "wave", f"failed on {s!r}: {plan!r}"


if __name__ == "__main__":
    test_parse_plan_strips_uppercase_json_and_whitespace_padded_fences()
    print("B5_TEST_PASS")
