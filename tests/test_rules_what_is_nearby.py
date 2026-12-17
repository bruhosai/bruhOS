"""Rules planner: \"what is nearby\" plans the same detect scan as \"what's around\"."""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody
from bruhos.types import Observation


def _plan(instruction: str):
    return RulesPlanner().plan(instruction, Observation())


@pytest.mark.parametrize(
    "instruction",
    [
        "What is nearby?",
        "What's nearby?",
        "Tell me what is nearby.",
        "What is nearby here?",
    ],
)
def test_what_is_nearby_plans_detect(instruction: str) -> None:
    assert _plan(instruction) == [("detect", {})]
    assert _plan(instruction) == _plan("What do you see?")
    assert _plan(instruction) == _plan("What's around?")


def test_what_is_nearby_episode_succeeds() -> None:
    episode = Runtime(SimBody(), RulesPlanner()).run("What is nearby?")
    assert episode.success
    assert [step["skill"] for step in episode.plan] == ["detect"]


def test_look_at_named_target_unchanged() -> None:
    assert _plan("Look at the red block.") == [("look_at", {"target": "red_block"})]


def test_what_was_nearby_stays_no_plan() -> None:
    assert _plan("What was nearby?") == []
