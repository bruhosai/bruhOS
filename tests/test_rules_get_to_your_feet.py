"""Rules planner: "get to your feet" plans stand_up like "stand up" / "get up"."""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody


def _plan(instruction: str) -> list[str]:
    calls = RulesPlanner().plan(instruction, Observation(t=0.0, frame=0), [])
    return [call.skill for call in calls]


@pytest.mark.parametrize(
    "instruction",
    [
        "Get to your feet.",
        "Please get to your feet.",
        "Can you get to your feet?",
        "Get to your feet now.",
    ],
)
def test_get_to_your_feet_plans_stand_up(instruction: str) -> None:
    assert _plan(instruction) == ["stand_up"]
    assert _plan(instruction) == _plan("Stand up.") == _plan("Get up.")


def test_episode_gets_to_its_feet() -> None:
    episode = Runtime(SimBody(), RulesPlanner()).run("Get to your feet.")
    assert episode.success
    assert [call["skill"] for call in episode.plan] == ["stand_up"]


def test_get_a_target_is_unchanged() -> None:
    calls = RulesPlanner().plan("Get the red block.", Observation(t=0.0, frame=0), [])
    assert [call.skill for call in calls] == ["walk_toward", "grab"]
    assert calls[0].args["target"] == "red_block"
    assert calls[1].args["target"] == "red_block"


def test_get_a_target_to_your_feet_is_unchanged() -> None:
    calls = RulesPlanner().plan(
        "Get the red block to your feet.", Observation(t=0.0, frame=0), []
    )
    assert [call.skill for call in calls] == ["walk_toward", "grab"]
    assert calls[0].args["target"] == "red_block"
    assert calls[1].args["target"] == "red_block"


def test_get_to_your_knees_is_unchanged() -> None:
    assert _plan("Get to your knees.") == []
