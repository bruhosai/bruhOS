import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(instruction):
    return [c.skill for c in RulesPlanner().plan(instruction, Observation(t=0, frame=0), [])]


@pytest.mark.parametrize("instruction", [
    "Walk to the red block while wiggling.",
    "Wiggle and wave hello.",
    "Wave while wiggling.",
    "Kick the ball while shuffling.",
    "Follow the line shuffling.",
    "Shuffle over and grab the red block.",
    "Carry the red block to the box while shuffling.",
    "Look at the red block while wiggling.",
    # A negator in an earlier clause binds to its own verb, not to a later
    # wiggle/shuffle marker: these must not plan the rest either.
    "Never wave, wiggle and grab the red block.",
    "Without wiggling, shuffle over and grab the red block.",
])
def test_wiggle_shuffle_instructions_plan_nothing(instruction):
    # No whitelist skill can express a wiggle/shuffle, so planning the rest
    # would report success for a movement that never happened.
    assert _plan(instruction) == []


@pytest.mark.parametrize("instruction,expected", [
    ("Walk to the red block.", ["walk_toward"]),
    ("Walk to the red block without wiggling.", ["walk_toward"]),
    ("Walk to the red block, do not shuffle.", ["walk_toward"]),
    ("Never wiggle, wave hello.", ["wave"]),
    ("Stop wiggling.", ["stop"]),
])
def test_controls_still_plan(instruction, expected):
    assert _plan(instruction) == expected
