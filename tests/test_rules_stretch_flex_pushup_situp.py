"""A stretch/flex/pushup/situp instruction must not plan only the supported half.

No catalog skill can express it: detect/look_at/walk_toward/follow_line/
grab/release/kick/wave/stand_up/stop take no such argument. Before the
fix a compound instruction planned only the supported action, so the
episode reported success for work that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _skills(text):
    return [c.skill for c in RulesPlanner().plan(text, Observation(t=0.0, frame=0), [])]


def test_rules_stretch_flex_pushup_situp_instructions_have_no_plan():
    for text in [
        "Stretch and wave hello.",
        "Flex, then kick the ball.",
        "Wave hello and do a pushup.",
        "Stand up and do a situp.",
        "Stretching, grab the red block.",
        "Kick the ball after flexing.",
        "Look at the red block and do a push-up.",
        "Follow the line, then do a sit-up.",
        "Put the red block in the box, then stretch.",
        "She flexes, then wave hello.",
        "Do not wave, stretch now.",
        "Never kick, flex now.",
        "Not only stretch, but wave hello too.",
        "Not just flex but kick the ball.",
        "Push - up and wave hello.",
        "Sit - up and wave hello.",
        "Push  up and wave hello.",
        "No, stretch and wave hello.",
    ]:
        assert _skills(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _skills("Walk to the red block.") == ["walk_toward"]
    assert _skills("Wave hello.") == ["wave"]
    assert _skills("Kick the ball.") == ["walk_toward", "kick"]
    assert _skills("Do not stretch, wave hello.") == ["wave"]
    assert _skills("Wave hello without flexing.") == ["wave"]
    assert _skills("Grab the red block, never do a pushup.") == ["walk_toward", "grab"]
    assert _skills("No stretching, wave hello.") == ["wave"]
    assert _skills("Do not ever stretch, wave hello.") == ["wave"]


def test_stop_still_wins():
    assert _skills("Stop stretching.") == ["stop"]
