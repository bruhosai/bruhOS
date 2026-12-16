"""A diagonal/zigzag path instruction must not plan the straight action.

"Walk diagonally to the red block." used to match the walk branch, drive
straight to the block, and report success; "Move in a zigzag to the box."
did the same. No whitelist skill takes a path shape, so these return no
plan, while plain instructions, following a diagonal/zigzag line itself,
a negated marker, and a stop are unchanged.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _skills(text):
    return [c.skill for c in RulesPlanner().plan(text, Observation(t=0.0, frame=1), [])]


@pytest.mark.parametrize("instruction", [
    "Walk diagonally to the red block.",
    "Go diagonally toward the ball.",
    "Approach the ball diagonally.",
    "Move in a zigzag to the blue cube.",
    "Walk in a zigzag pattern to the box.",
    "Walk zigzag to the red block.",
    "Zigzag to the red block.",
    "Take a diagonal path to the red block.",
    "Walk a diagonal route to the ball.",
    "Carry the red block diagonally to the box.",
    "Kick the ball diagonally.",
    "Follow the line in a zigzag.",
    "Look diagonally at the red block.",
])
def test_diagonal_or_zigzag_instruction_has_no_plan(instruction):
    assert _skills(instruction) == []


@pytest.mark.parametrize("instruction,skills", [
    ("Walk to the red block.", ["walk_toward"]),
    ("Follow the diagonal line.", ["follow_line"]),
    ("Follow the zigzag line.", ["follow_line"]),
    ("Walk to the red block, not diagonally.", ["walk_toward"]),
    ("Walk straight to the red block, not in a zigzag.", ["walk_toward"]),
    ("Kick the ball.", ["walk_toward", "kick"]),
    ("Put the red block in the box.",
     ["detect", "walk_toward", "grab", "walk_toward", "release"]),
    ("Follow the line.", ["follow_line"]),
    ("Look at the red block.", ["look_at"]),
    ("Grab the red block.", ["walk_toward", "grab"]),
    ("Stop diagonally.", ["stop"]),
])
def test_plain_instructions_unchanged(instruction, skills):
    assert _skills(instruction) == skills
