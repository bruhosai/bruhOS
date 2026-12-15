"""Rules planner: already holding the named object means deliver, not re-fetch.

With obs.holding == "red_block", "Put the red block in the box." planned
detect(red_block) -> walk -> grab -> ... even though the held object is not a
visible detection, so detect scanned a full revolution and failed. That is
the normal replan path after a failed walk to the box.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(instruction, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(instruction, obs, [])]


def test_already_holding_named_target_delivers_it():
    assert _plan("Put the red block in the box.", holding="red_block") == [
        ("walk_toward", {"target": "box"}), ("release", {})]


def test_partial_names_match_the_held_object():
    for instruction in ("Put the red one in the box.", "Put the block in the box."):
        assert _plan(instruction, holding="red_block") == [
            ("walk_toward", {"target": "box"}), ("release", {})], instruction


def test_holding_a_different_object_still_fetches():
    plan = _plan("Put the red block in the box.", holding="blue_block")
    assert plan[0] == ("detect", {"target": "red_block"})


def test_not_holding_still_fetches():
    plan = _plan("Put the red block in the box.")
    assert plan == [("detect", {"target": "red_block"}),
                    ("walk_toward", {"target": "red_block"}),
                    ("grab", {}),
                    ("walk_toward", {"target": "box"}),
                    ("release", {})]
