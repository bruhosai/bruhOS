"""Rules planner: "stay where you are" is stop, like "freeze".

On the base planner the stop branch knew "stop", "halt" and "freeze" but
not the equally ordinary "stay where you are", so the instruction fell
through every branch and returned no plan at all.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text", [
    "Stay where you are.",
    "Please stay where you are.",
    "Can you stay where you are?",
    "Stay where you are now.",
    "Stay where you are, please.",
])
def test_stay_where_you_are_plans_stop(text):
    assert _plan(text) == [("stop", {})]
    assert _plan(text) == _plan("Freeze.")
    assert _plan(text) == _plan("Stop.")


def test_episode_stays_where_it_is():
    ep = Runtime(SimBody(), RulesPlanner()).run("Stay where you are.")
    assert ep.success, ep.end_reason
    assert ep.end_reason == "stopped"
    assert [c["skill"] for c in ep.plan] == ["stop"]


def test_bare_stay_is_unchanged():
    assert _plan("Stay.") == []


def test_stayed_where_you_were_is_unchanged():
    # Past tense stays no plan, as before.
    assert _plan("Stayed where you were.") == []


def test_where_are_you_is_unchanged():
    # A bare "where" question still has no target and no plan.
    assert _plan("Where are you?") == []
