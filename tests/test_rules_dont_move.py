"""Rules planner: "don't move" is stop, like "freeze".

On the base planner the stop branch knew "stop", "halt" and "freeze"
but not the equally ordinary "don't move", so the instruction fell
through every branch and returned no plan.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "Don't move.",
    "Please don't move.",
    "Do not move.",
    "Don't move now.",
    "Don't move, please.",
])
def test_dont_move_plans_stop(text):
    assert _plan(text) == [("stop", {})]
    assert _plan(text) == _plan("Freeze.")
    assert _plan(text) == _plan("Stop.")


def test_bare_move_is_unchanged():
    # A bare "move" with no target stays no plan, as before.
    assert _plan("Move.") == []


def test_didnt_move_is_unchanged():
    # Past tense stays no plan, as before.
    assert _plan("You didn't move.") == []


def test_why_dont_you_move_is_unchanged():
    # A question about moving is not an instruction to stop.
    assert _plan("Why don't you move?") == []
