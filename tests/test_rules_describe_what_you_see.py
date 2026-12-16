import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody


def _plan(goal):
    return [(c.skill, c.args) for c in RulesPlanner().plan(goal, None, None)]


@pytest.mark.parametrize(
    "goal",
    [
        "describe what you see",
        "please describe what you see",
        "can you describe what you see",
        "describe what you see around you",
    ],
)
def test_describe_what_you_see_plans_the_scan(goal):
    assert _plan(goal) == [("detect", {})] == _plan("what do you see")


def test_describe_what_you_see_episode_succeeds():
    ep = Runtime(SimBody(), RulesPlanner()).run("describe what you see")
    assert ep.success
    assert [c["skill"] for c in ep.plan] == ["detect"]


def test_look_at_red_block_unchanged():
    assert _plan("look at the red block") == [("look_at", {"target": "red_block"})]


def test_describe_what_you_saw_has_no_plan():
    assert _plan("describe what you saw") == []


def test_describe_near_red_block_stays_targeted():
    assert _plan("describe what you see near the red block") == [
        ("detect", {"target": "red_block"})
    ]
