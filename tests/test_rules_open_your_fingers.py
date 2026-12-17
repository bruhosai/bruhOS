import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.types import Observation


def plan(instruction, holding=None):
    planner = RulesPlanner()
    calls = planner.plan(
        instruction,
        Observation(t=0.0, frame=0, holding=holding),
        [],
    )
    return [(call.skill, call.args) for call in calls]


@pytest.mark.parametrize(
    "instruction",
    [
        "Open your fingers.",
        "Please open your fingers.",
        "Can you open your fingers?",
        "Open your fingers now.",
        "Open your fingers, please.",
    ],
)
def test_open_your_fingers_plans_release(instruction):
    assert plan(instruction) == [("release", {})]
    assert plan(instruction) == plan("Open your hand.")
    assert plan(instruction) == plan("Release.")


def test_open_your_fingers_while_holding_plans_release():
    assert plan("Open your fingers.", holding="red_block") == [
        ("release", {})
    ]


@pytest.mark.parametrize(
    "instruction",
    [
        "Open.",
        "Opened your fingers.",
        "Are your fingers open?",
    ],
)
def test_open_your_fingers_lookalikes_plan_nothing(instruction):
    assert plan(instruction) == []
