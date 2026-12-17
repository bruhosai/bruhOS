from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(instruction):
    return [(c.skill, c.args) for c in RulesPlanner().plan(instruction, Observation(t=0.0, frame=1), [])]


def test_bring_a_target_fetches_it_like_pick_up():
    expected = [("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("pick up the red block") == expected
    assert _plan("bring me the red block") == expected
    # Bringing to the box still goes through the into-box plan.
    assert _plan("bring the red block to the box")[-1] == ("release", {})
