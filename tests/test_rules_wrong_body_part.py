"""A kick/grab named for the wrong body part must not plan the skill.

"Kick the ball with your head." used to match the kick branch, kick with
the right foot, and report success; "Grab the red block with your
mouth." likewise grabbed with the hand. kick takes a single foot
(choices left/right) and grab/release close and open the one hand, so
these return no plan, while the named foot/hand, a negated marker, and
a stop are unchanged.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _skills(text):
    return [c.skill for c in RulesPlanner().plan(text, Observation(t=0.0, frame=1), [])]


@pytest.mark.parametrize("instruction", [
    "Kick the ball with your head.",
    "Kick the ball with your left knee.",
    "Kick the ball using your elbow.",
    "Kick the ball with your hand.",
    "Grab the red block with your mouth.",
    "Pick up the ball with your teeth.",
    "Take the block with your foot.",
    "Put the red block in the box with your chin.",
    "Hold the ball with your toes.",
    "Release the ball with your elbow.",
])
def test_wrong_body_part_instruction_has_no_plan(instruction):
    assert _skills(instruction) == []


@pytest.mark.parametrize("instruction,skills", [
    ("Kick the ball with your left foot.", ["walk_toward", "kick"]),
    ("Kick the ball with your right leg.", ["walk_toward", "kick"]),
    ("Kick the ball, not with your head, with your left foot.",
     ["walk_toward", "kick"]),
    ("Grab the red block with your hand.", ["walk_toward", "grab"]),
    ("Pick up the ball with your right hand.", ["walk_toward", "grab"]),
    ("Put the red block in the box.", 
     ["detect", "walk_toward", "grab", "walk_toward", "release"]),
    ("Release the ball.", ["release"]),
    ("Walk to the red block.", ["walk_toward"]),
    ("Wave.", ["wave"]),
    ("Stop.", ["stop"]),
])
def test_named_body_part_instructions_unchanged(instruction, skills):
    assert _skills(instruction) == skills
