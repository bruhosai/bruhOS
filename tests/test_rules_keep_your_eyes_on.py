import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.core.types import Observation


def plan(goal):
    return [(call.skill, call.args) for call in RulesPlanner().plan(goal, Observation())]


@pytest.mark.parametrize(
    "goal,target",
    [
        ("Keep your eyes on the red block", "red_block"),
        ("Please keep your eyes on the blue ball", "blue_ball"),
        ("Keep your eye on the red block", "red_block"),
        ("Keep your eyes on the box", "box"),
        ("Keep your eyes on the green cube", "green_block"),
    ],
)
def test_keep_your_eyes_on_looks_at_target(goal, target):
    assert plan(goal) == [("look_at", {"target": target})]


def test_keep_your_eyes_on_matches_look_at():
    assert plan("Keep your eyes on the red block") == plan("Look at the red block")


@pytest.mark.parametrize(
    "goal,target",
    [
        ("Look at the red block", "red_block"),
        ("Face the blue ball", "blue_ball"),
    ],
)
def test_look_and_face_unchanged(goal, target):
    assert plan(goal) == [("look_at", {"target": target})]


@pytest.mark.parametrize(
    "goal",
    [
        "Keep your eyes on it",
        "Keep your eyes open",
        "Keep the red block",
    ],
)
def test_no_target_no_plan(goal):
    assert plan(goal) == []
