"""A negated instruction must not plan the very action it forbids."""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [c.skill for c in RulesPlanner().plan(text, SimBody().observe(), [])]


def test_negated_actions_plan_nothing():
    for text in (
        "Don't kick the ball.",
        "Do not wave.",
        "Never pick up the red block.",
        "Please do not follow the line.",
        "Don't stop.",
        "Do not ever grab the blue block.",
    ):
        assert _plan(text) == [], text


def test_negated_kick_does_not_kick_end_to_end():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Don't kick the ball.")
    assert ep.plan == []
    assert ep.end_reason == "no plan for instruction"
    assert body.world.events == []


def test_positive_instructions_still_plan():
    assert _plan("Wave hello.") == ["wave"]
    assert _plan("Kick the ball.") == ["walk_toward", "kick"]
    # "not" contrasting the target is not a negated action.
    assert _plan("Pick up the red block, not the blue one.") == ["walk_toward", "grab"]
