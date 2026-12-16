"""A sideways/lateral instruction must not plan the forward-facing action.

"Walk sideways to the red block." used to match the walk branch, drive
forward-facing to the block, and report success; "Kick the ball
sideways." kicked it forward. No whitelist skill takes a direction or
gait, so these return no plan, while plain instructions, a negated
marker, a bare "side", and a stop are unchanged.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _skills(text):
    return [c.skill for c in RulesPlanner().plan(text, Observation(t=0.0, frame=1), [])]


@pytest.mark.parametrize("instruction", [
    "Walk sideways to the red block.",
    "Go sideways to the ball.",
    "Move laterally to the blue cube.",
    "Approach the ball sideways.",
    "Walk with side steps to the red block.",
    "Crab walk to the ball.",
    "Walk like a crab to the red block.",
    "Carry the red block sideways to the box.",
    "Kick the ball sideways.",
    "Follow the line sideways.",
    "Look sideways at the red block.",
    "Grab the red block sideways.",
])
def test_sideways_instruction_has_no_plan(instruction):
    assert _skills(instruction) == []


@pytest.mark.parametrize("instruction,skills", [
    ("Walk to the red block.", ["walk_toward"]),
    ("Walk to the side of the red block.", ["walk_toward"]),
    ("Walk to the red block, not sideways.", ["walk_toward"]),
    ("Kick the ball.", ["walk_toward", "kick"]),
    ("Put the red block in the box.",
     ["detect", "walk_toward", "grab", "walk_toward", "release"]),
    ("Follow the line.", ["follow_line"]),
    ("Wave hello.", ["wave"]),
    ("Look at the red block.", ["look_at"]),
    ("Grab the red block.", ["walk_toward", "grab"]),
    ("Stop sideways.", ["stop"]),
])
def test_plain_instructions_unchanged(instruction, skills):
    assert _skills(instruction) == skills
