import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


@pytest.mark.parametrize("instruction", [
    "Take the red block to the box.",
    "Get the red block into the box.",
])
def test_take_get_object_into_box_plans_full_delivery(instruction):
    plan = RulesPlanner().plan(instruction, Observation(t=0.0, frame=1), [])
    assert [(c.skill, c.args) for c in plan] == [
        ("detect", {"target": "red_block"}),
        ("walk_toward", {"target": "red_block"}),
        ("grab", {}),
        ("walk_toward", {"target": "box"}),
        ("release", {}),
    ]


def test_take_object_without_box_still_only_picks_it_up():
    plan = RulesPlanner().plan("Take the red block.", Observation(t=0.0, frame=1), [])
    assert [c.skill for c in plan] == ["walk_toward", "grab"]
