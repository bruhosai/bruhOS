"""A sprint/jog instruction must not plan only the supported half.

No catalog skill can express it: detect/look_at/walk_toward/follow_line/
grab/release/kick/wave/stand_up/stop take no such argument. Before the
fix a compound instruction planned only the supported action, so the
episode reported success for work that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _skills(text):
    return [c.skill for c in RulesPlanner().plan(text, Observation(t=0.0, frame=0), [])]


def test_rules_sprint_jog_instructions_have_no_plan():
    for text in [
        "Sprint to the red block and wave hello.",
        "Jog, then kick the ball.",
        "Wave hello and sprint.",
        "Stand up and jog.",
        "Sprinting across the room, grab the red block.",
        "Kick the ball after jogging.",
        "Look at the red block and sprint.",
        "Follow the line, then jog.",
        "Put the red block in the box, then sprint.",
        "She jogs, then wave hello.",
        "Do not wave, sprint now.",
        "Never kick, jog now.",
        "Do not kick, jog now.",
        "No, sprint and wave hello.",
    ]:
        assert _skills(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _skills("Walk to the red block.") == ["walk_toward"]
    assert _skills("Wave hello.") == ["wave"]
    assert _skills("Kick the ball.") == ["walk_toward", "kick"]
    assert _skills("Do not sprint, wave hello.") == ["wave"]
    assert _skills("Wave hello without jogging.") == ["wave"]
    assert _skills("Grab the red block, never jog.") == ["walk_toward", "grab"]
    assert _skills("No sprinting, wave hello.") == ["wave"]
    assert _skills("Do not ever sprint, wave hello.") == ["wave"]


def test_stop_still_wins():
    assert _skills("Stop sprinting.") == ["stop"]
