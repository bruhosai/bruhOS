import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.core.types import Observation


def _plan(instruction: str) -> list[tuple[str, dict]]:
    planner = RulesPlanner()
    observation = Observation(t=0.0, frame=0, holding=None)
    return [(call.skill, call.args) for call in planner.plan(instruction, observation, [])]


@pytest.mark.parametrize(
    "instruction",
    [
        "Stay with me.",
        "Please stay with me.",
        "Stay with me now.",
        "Stay with me, please.",
        "Stay with me here.",
    ],
)
def test_stay_with_me_stops(instruction: str) -> None:
    assert _plan(instruction) == [("stop", {})]
    assert _plan(instruction) == _plan("Freeze.")
    assert _plan(instruction) == _plan("Stop.")


@pytest.mark.parametrize(
    "instruction",
    [
        "Stay.",
        "You stayed with me.",
        "Are you staying with me?",
    ],
)
def test_stay_with_me_controls_unchanged(instruction: str) -> None:
    assert _plan(instruction) == []


def test_go_to_target_unchanged() -> None:
    assert ("walk_toward", {"target": "red_block"}) in _plan("Go to the red block.")
