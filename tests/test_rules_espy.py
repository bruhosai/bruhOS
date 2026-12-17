from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(instruction):
    return [(c.skill, c.args.get("target")) for c in
            RulesPlanner().plan(instruction, Observation(t=0.0, frame=1), [])]


def test_espy_detects_like_see():
    assert _plan("see the red block") == [("detect", "red_block")]
    assert _plan("espy the red block") == [("detect", "red_block")]
