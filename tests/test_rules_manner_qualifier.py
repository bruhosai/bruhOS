"""A speed/force manner no skill can express must not plan the skill.

"Walk to the red block slowly." used to match the walk branch and walk
at the body's fixed gait; "Kick the ball gently." kicked with the usual
force; both reported success. walk_toward takes only a target/stop
distance, kick only a foot, and grab/release/wave take no arguments, so
a named speed/force manner returns no plan, while plain instructions, a
negated manner, a bare adjective ("the hard ball"), and a stop are
unchanged.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _skills(text):
    return [c.skill for c in RulesPlanner().plan(text, Observation(t=0.0, frame=1), [])]


@pytest.mark.parametrize("instruction", [
    "Walk to the red block slowly.",
    "Go to the ball quickly.",
    "Kick the ball gently.",
    "Kick the ball really hard.",
    "Kick the ball as hard as you can.",
    "Grab the red block softly.",
    "Pick up the ball quickly.",
    "Put the red block in the box slowly.",
    "Wave quickly.",
    "Release the ball gently.",
    "Follow the line at full speed.",
])
def test_manner_qualified_instruction_has_no_plan(instruction):
    assert _skills(instruction) == []


@pytest.mark.parametrize("instruction,skills", [
    ("Walk to the red block.", ["walk_toward"]),
    ("Kick the ball.", ["walk_toward", "kick"]),
    ("Kick the hard ball.", ["walk_toward", "kick"]),
    ("Kick the fast ball.", ["walk_toward", "kick"]),
    ("Kick the ball, not gently.", ["walk_toward", "kick"]),
    ("Walk to the red block, not slowly.", ["walk_toward"]),
    ("Grab the red block.", ["walk_toward", "grab"]),
    ("Put the red block in the box.",
     ["detect", "walk_toward", "grab", "walk_toward", "release"]),
    ("Wave.", ["wave"]),
    ("Stop slowly.", ["stop"]),
])
def test_plain_instructions_unchanged(instruction, skills):
    assert _skills(instruction) == skills
