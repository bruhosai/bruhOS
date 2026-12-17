import pytest

from bruhos.body.sim import SimBody
from bruhos.brain import make_planner
from bruhos.runtime import Runtime

FULL = [
    "detect(red_block)",
    "walk_toward(red_block)",
    "grab",
    "walk_toward(box)",
    "release",
]


def plan(instruction, holding=None):
    body = SimBody()
    if holding is not None:
        body.world.holding = holding
    return make_planner("rules").plan(instruction, body.observe(), [])


@pytest.mark.parametrize(
    "instruction",
    [
        "Lower the red block into the box.",
        "Lower the red block in the box.",
        "Lower the red cube inside the basket.",
    ],
)
def test_lower_into_box_plans_the_full_delivery(instruction):
    assert plan(instruction) == FULL
    assert plan(instruction) == plan(instruction.replace("Lower", "Put", 1))


def test_lower_it_into_the_box_while_holding():
    assert plan("Lower it into the box.", holding="red_block") == [
        "walk_toward(box)",
        "release",
    ]


def test_lower_into_box_episode_succeeds():
    body = SimBody()
    result = Runtime(body, make_planner("rules")).run("Lower the red block into the box.")
    assert result.success, result.reason
    assert body.world.in_box("red_block")


@pytest.mark.parametrize(
    "instruction",
    ["Lower the red block.", "Lower your hand.", "Lowered the red block into the box."],
)
def test_lower_without_a_box_destination_or_in_the_past_tense_has_no_plan(instruction):
    assert plan(instruction) == []
