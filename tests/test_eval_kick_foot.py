from bruhos.brain.base import Planner
from bruhos.eval.runner import load_prompts, run_eval
from bruhos.schemas import Observation, SkillCall


class _FixedPlan(Planner):
    name = "fixed"

    def __init__(self, calls: list[SkillCall]):
        self._calls = calls

    def plan(self, instruction: str, obs: Observation, catalog=None) -> list[SkillCall]:
        return list(self._calls)


def _left_kick_prompt() -> list[dict]:
    return [p for p in load_prompts() if p["text"] == "Kick the ball with your left foot."]


def test_eval_rejects_missed_left_kick_followed_by_right_foot_contact():
    wrong_foot_plan = [
        SkillCall("kick", {"foot": "left"}),
        SkillCall("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        SkillCall("kick", {"foot": "right"}),
    ]
    report = run_eval(lambda: _FixedPlan(wrong_foot_plan), prompts=_left_kick_prompt())
    assert len(report.results) == 1
    assert report.results[0].passed is False
    assert report.results[0].failed_checks == ["event:kicked:yellow_ball:left"]


def test_eval_accepts_actual_left_foot_ball_contact():
    correct_plan = [
        SkillCall("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        SkillCall("kick", {"foot": "left"}),
    ]
    report = run_eval(lambda: _FixedPlan(correct_plan), prompts=_left_kick_prompt())
    assert len(report.results) == 1
    assert report.results[0].passed is True
    assert report.results[0].failed_checks == []
