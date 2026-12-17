from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(instruction):
    return [(c.skill, c.args) for c in RulesPlanner().plan(instruction, Observation(t=0.0, frame=1), [])]


def test_ramble_and_footslog_to_a_target_walk_toward_it():
    assert _plan("walk to the red block") == [("walk_toward", {"target": "red_block"})]
    assert _plan("ramble to the red block") == [("walk_toward", {"target": "red_block"})]
    assert _plan("footslog to the red block") == [("walk_toward", {"target": "red_block"})]
