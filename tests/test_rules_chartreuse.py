from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(instruction):
    return [(c.skill, c.args.get("target")) for c in
            RulesPlanner().plan(instruction, Observation(t=0.0, frame=1), [])]


def test_chartreuse_target_keeps_its_color_like_red():
    assert _plan("pick up the red block") == [("walk_toward", "red_block"), ("grab", None)]
    assert _plan("pick up the chartreuse block") == [("walk_toward", "chartreuse_block"), ("grab", None)]
