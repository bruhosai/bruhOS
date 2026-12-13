"""An explicit distance/duration bound no skill can express must not plan.

"Walk halfway to the red block." used to match the walk branch and walk
all the way; "Wave for thirty seconds." waved once; "Walk to within a
meter of the red block." walked to the default stop distance. No
whitelist skill can stop halfway, walk only two metres, stay a metre
away, or wave/hold/look for ten seconds, so a named bound returns no
plan, while plain instructions, "for me", "for the second time", a
negated bound, and a stop are unchanged.
"""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _skills(text):
    return [c.skill for c in RulesPlanner().plan(text, Observation(t=0.0, frame=1), [])]


@pytest.mark.parametrize("instruction", [
    "Walk halfway to the red block.",
    "Walk partway to the ball.",
    "Walk to the red block for two meters.",
    "Go to the ball for ten seconds.",
    "Walk to within a meter of the red block.",
    "Carry the red block halfway to the box.",
    "Follow the line for one minute.",
    "Wave for thirty seconds.",
    "Hold the red block for ten seconds.",
    "Look at the red block for five seconds.",
    "Stand up for a minute.",
    "Grab the red block for a few seconds.",
])
def test_bounded_extent_instruction_has_no_plan(instruction):
    assert _skills(instruction) == []


@pytest.mark.parametrize("instruction,skills", [
    ("Walk to the red block.", ["walk_toward"]),
    ("Walk to the red block for me.", ["walk_toward"]),
    ("Walk to the red block, not halfway.", ["walk_toward"]),
    ("Kick the ball for the second time.", ["walk_toward", "kick"]),
    ("Grab the red block.", ["walk_toward", "grab"]),
    ("Put the red block in the box.",
     ["detect", "walk_toward", "grab", "walk_toward", "release"]),
    ("Follow the line.", ["follow_line"]),
    ("Wave for me.", ["wave"]),
    ("Look at the red block.", ["look_at"]),
    ("Stop halfway.", ["stop"]),
])
def test_plain_instructions_unchanged(instruction, skills):
    assert _skills(instruction) == skills
