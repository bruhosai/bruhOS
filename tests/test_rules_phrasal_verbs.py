"""Separable phrasal verbs in the offline rules planner.

"Pick up the red block" plans walk+grab, but the equally natural separable
form "Pick the red block up" returned no plan, and "Put it down" / "Set the
red block down" never reached the release skill that "Drop it" reaches.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_pick_object_up_plans_like_pick_up_object():
    assert _plan("Pick the red block up.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Pick the blue one up, please.") == [
        ("walk_toward", {"target": "blue"}), ("grab", {})]


def test_put_or_set_down_releases():
    for text in ("Put it down.", "Set it down.", "Put down the red block.",
                 "Set the red block down."):
        assert _plan(text, holding="red_block") == [("release", {})], text


def test_put_into_box_still_wins_over_put_down():
    assert _plan("Put the red block in the box.") == [
        ("detect", {"target": "red_block"}), ("walk_toward", {"target": "red_block"}),
        ("grab", {}), ("walk_toward", {"target": "box"}), ("release", {})]
