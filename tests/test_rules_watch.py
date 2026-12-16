"""Rules planner: "watch/stare/gaze at <object>" is look_at, like "look at ...".

On the base planner the look branch only knew look/face/turn, so these
instructions fell through every later branch and returned no plan at all.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody


def _plan(text):
    obs = Observation(t=0.0, frame=0)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


@pytest.mark.parametrize("text,target", [
    ("Watch the red ball.", "red_ball"),
    ("Stare at the blue block.", "blue_block"),
    ("Gaze at the box.", "box"),
    ("Watch the green cube.", "green_block"),
])
def test_watch_stare_gaze_plan_look_at(text, target):
    assert _plan(text) == [("look_at", {"target": target})]


def test_episode_watches_the_red_block():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Watch the red block.")
    assert ep.success, ep.end_reason
    assert [c["skill"] for c in ep.plan] == ["look_at"]


def test_watch_without_a_target_is_unchanged():
    # No named object (e.g. a warning): still no plan, exactly as before.
    assert _plan("Watch out.") == []
    assert _plan("Watch.") == []
