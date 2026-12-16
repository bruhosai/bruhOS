"""Rules planner: "look about" is a scan, like "look around".

On the base planner the scan branch only knew "look around", so the equally
standard "look about" fell through every branch and returned no plan at all.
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
    "Look about.",
    "Look about the room.",
    "Look about your surroundings.",
    "Look about the area.",
])
def test_look_about_plans_the_scan(text):
    assert _plan(text) == [("detect", {})]
    assert _plan(text) == _plan(text.replace("about", "around"))


def test_episode_looks_about_the_room():
    ep = Runtime(SimBody(), RulesPlanner()).run("Look about the room.")
    assert ep.success, ep.end_reason
    assert [c["skill"] for c in ep.plan] == ["detect"]


def test_looked_about_past_tense_is_unchanged():
    # Whole-word matching only: the past tense stays no plan, as before.
    assert _plan("Looked about the room.") == []
