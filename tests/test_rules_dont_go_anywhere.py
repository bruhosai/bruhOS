"""Rules planner: "don't go anywhere" plans the same stop as "freeze"."""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Imu, LineReading, Observation


def _plan(instruction: str):
    observation = Observation(
        t=0,
        frame=0,
        objects=[],
        imu=Imu(),
        line=LineReading(visible=False, offset=0.0),
    )
    calls = RulesPlanner().plan(instruction, observation, [])
    return [(call.skill, call.args) for call in calls]


@pytest.mark.parametrize(
    "instruction",
    [
        "Don't go anywhere.",
        "Please don't go anywhere.",
        "Do not go anywhere.",
        "Don't go anywhere now.",
        "Don't go anywhere, please.",
    ],
)
def test_dont_go_anywhere_stops(instruction: str):
    assert _plan(instruction) == [("stop", {})]
    assert _plan(instruction) == _plan("Freeze.")
    assert _plan(instruction) == _plan("Stop.")


def test_bare_go_has_no_plan():
    assert _plan("Go.") == []


def test_past_tense_has_no_plan():
    assert _plan("You didn't go anywhere.") == []


def test_question_has_no_plan():
    assert _plan("Why don't you go anywhere?") == []


def test_go_to_named_target_still_walks():
    assert _plan("Go to the red block.") == [("walk_toward", {"target": "red_block"})]
