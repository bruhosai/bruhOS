"""A backwards/reverse instruction must not plan the forward action.

"Walk backwards to the red block." used to match the walk branch, drive
forward to the block, and report success -- the opposite of the motion
asked for. No whitelist skill takes a direction, so these return no plan,
while forward instructions, a negated marker, and a stop are unchanged.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _skills(text):
    return [c.skill for c in RulesPlanner().plan(text, Observation(t=0.0, frame=1), [])]


@pytest.mark.parametrize("instruction", [
    "Walk backwards to the red block.",
    "Walk backward to the blue cube.",
    "Go in reverse to the ball.",
    "Approach the ball in reverse.",
    "Kick the ball backwards.",
    "Follow the line backwards.",
    "Look backwards at the red block.",
    "Wave and then walk backwards to the ball.",
])
def test_backwards_instruction_has_no_plan(instruction):
    assert _skills(instruction) == []


@pytest.mark.parametrize("instruction,skills", [
    ("Walk to the red block.", ["walk_toward"]),
    ("Walk to the red block, not backwards.", ["walk_toward"]),
    ("Kick the ball.", ["walk_toward", "kick"]),
    ("Follow the line.", ["follow_line"]),
    ("Look at the red block.", ["look_at"]),
    ("Get back up.", ["stand_up"]),
    ("Wave.", ["wave"]),
    ("Stop and walk backwards.", ["stop"]),
    ("Put the red block in the box.",
     ["detect", "walk_toward", "grab", "walk_toward", "release"]),
])
def test_forward_instructions_unchanged(instruction, skills):
    assert _skills(instruction) == skills
