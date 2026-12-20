from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(instruction):
    return [(c.skill, c.args) for c in RulesPlanner().plan(instruction, Observation(t=0.0, frame=1), [])]


def test_mediumspringgreen_target_keeps_its_color_like_red():
    assert _plan("grab the red block") == [("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("grab the mediumspringgreen block") == [("walk_toward", {"target": "mediumspringgreen_block"}),
                                                 ("grab", {})]
