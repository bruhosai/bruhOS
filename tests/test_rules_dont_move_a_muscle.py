"""Rules planner: "don't move a muscle" is stop, like "freeze".

On the base planner the stop branch knew "stop", "halt" and "freeze"
but not the equally ordinary "don't move a muscle", so the
instruction fell through every branch and returned no plan.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=None)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "Don't move a muscle.",
    "Please don't move a muscle.",
    "Do not move a muscle.",
    "Don't move a muscle now.",
    "Don't move a muscle, please.",
])
def test_dont_move_a_muscle_plans_stop(text):
    assert _plan(text) == [("stop", {})]
    assert _plan(text) == _plan("Freeze.")
    assert _plan(text) == _plan("Stop.")


def test_bare_move_a_muscle_is_unchanged():
    # A bare "move a muscle" with no negation stays no plan, as before.
    assert _plan("Move a muscle.") == []


def test_didnt_move_a_muscle_is_unchanged():
    # Past tense stays no plan, as before.
    assert _plan("You didn't move a muscle.") == []


def test_move_target_is_unchanged():
    # Moving a named target still walks toward it, as before.
    assert _plan("Move the red block.") == [("walk_toward", {"target": "red_block"})]


def test_move_to_target_is_unchanged():
    assert _plan("Move to the red block.") == [("walk_toward", {"target": "red_block"})]
