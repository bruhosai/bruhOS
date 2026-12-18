"""A negated instruction plans nothing, not the thing it forbids."""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(instruction):
    return [(c.skill, c.args) for c in RulesPlanner().plan(instruction, Observation(t=0.0, frame=1), [])]


def test_negated_instructions_plan_nothing():
    assert _plan("walk to the red block") == [("walk_toward", {"target": "red_block"})]
    assert _plan("don't walk to the red block") == []
    assert _plan("do not walk to the red block") == []
    assert _plan("never grab the red block") == []
    assert _plan("do not stop") == []
    assert _plan("don't ever kick the ball") == []


def test_negation_of_a_target_still_plans():
    # "not" before a target, not a verb, is not a negated instruction.
    assert _plan("walk to the red block, not the blue one") == [
        ("walk_toward", {"target": "red_block"})
    ]
