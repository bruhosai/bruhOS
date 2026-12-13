"""A both-limbs kick/grab must not plan the one-limb skill.

"Kick the ball with both feet." used to match the kick branch, kick with
the right foot only, and report success; "Grab the red block with both
hands." likewise grabbed one-handed. kick takes a single foot (choices
left/right) and grab closes the one hand, so these return no plan, while
one-limb instructions, a negated marker, standing on both feet, and a
stop are unchanged.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _skills(text):
    return [c.skill for c in RulesPlanner().plan(text, Observation(t=0.0, frame=1), [])]


@pytest.mark.parametrize("instruction", [
    "Kick the ball with both feet.",
    "Kick the ball with both legs.",
    "Kick with two feet.",
    "Kick the ball with your left and right foot.",
    "Grab the red block with both hands.",
    "Pick up the ball with two hands.",
    "Take the block with your right and left hand.",
    "Put the red block in the box with both hands.",
    "Hold the ball with both hands.",
    "Release the ball with both hands.",
])
def test_both_limbs_instruction_has_no_plan(instruction):
    assert _skills(instruction) == []


@pytest.mark.parametrize("instruction,skills", [
    ("Kick the ball with your left foot.", ["walk_toward", "kick"]),
    ("Kick the ball.", ["walk_toward", "kick"]),
    ("Kick the ball, not with both feet, just your left.", ["walk_toward", "kick"]),
    ("Grab the red block.", ["walk_toward", "grab"]),
    ("Put the red block in the box.",
     ["detect", "walk_toward", "grab", "walk_toward", "release"]),
    ("Stand up on both feet.", ["stand_up"]),
    ("Walk to the red block.", ["walk_toward"]),
    ("Wave.", ["wave"]),
    ("Stop.", ["stop"]),
])
def test_one_limb_instructions_unchanged(instruction, skills):
    assert _skills(instruction) == skills
