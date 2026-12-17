import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text):
    obs = Observation(t=0.0, frame=0, holding=None)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize(
    "text",
    [
        "Don't take another step.",
        "Please don't take another step.",
        "Do not take another step.",
        "Don't take another step now.",
        "Don't take another step, please.",
    ],
)
def test_dont_take_another_step_plans_stop(text):
    assert _plan(text) == [("stop", {})]
    assert _plan(text) == _plan("Freeze.")
    assert _plan(text) == _plan("Stop.")


@pytest.mark.parametrize(
    "text,expected",
    [
        ("Freeze.", [("stop", {})]),
        ("Stop.", [("stop", {})]),
        ("Take another step.", []),
        ("You didn't take another step.", []),
        ("Take the red block.", [("walk_toward", {"target": "red_block"}), ("grab", {})]),
    ],
)
def test_unchanged_cases(text, expected):
    assert _plan(text) == expected
