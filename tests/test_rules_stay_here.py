"""Rules planner: "stay here" is stop, like "freeze".

On the base planner the stop branch knew "stop", "halt" and "freeze"
but not the equally ordinary "stay here", so the instruction fell
through every branch (the walk branch needs a named target object)
and returned no plan.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "Stay here.",
    "Please stay here.",
    "Stay here now.",
    "Stay here, please.",
    "Stay here with me.",
])
def test_stay_here_plans_stop(text):
    assert _plan(text) == [("stop", {})]
    assert _plan(text) == _plan("Freeze.")
    assert _plan(text) == _plan("Stop.")


def test_bare_stay_is_unchanged():
    # A bare "stay" with no "here" stays no plan, as before.
    assert _plan("Stay.") == []


def test_stayed_here_is_unchanged():
    # Past tense stays no plan, as before.
    assert _plan("You stayed here.") == []


def test_staying_here_question_is_unchanged():
    # A question about staying is not an instruction to stop.
    assert _plan("Are you staying here?") == []


def test_go_to_target_is_unchanged():
    # Going to a named target still walks toward it, as before.
    assert _plan("Go to the red block.") == [("walk_toward", {"target": "red_block"})]
