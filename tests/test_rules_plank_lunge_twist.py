"""A plank/lunge/twist instruction must not plan only the supported half.

No catalog skill can express it: detect/look_at/walk_toward/follow_line/
grab/release/kick/wave/stand_up/stop take no such argument. Before the
fix a compound instruction planned only the supported action, so the
episode reported success for work that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _skills(text):
    return [c.skill for c in RulesPlanner().plan(text, Observation(t=0.0, frame=0), [])]


def test_rules_plank_lunge_twist_instructions_have_no_plan():
    for text in [
        "Do a plank and wave hello.",
        "Lunge, then kick the ball.",
        "Wave hello and twist.",
        "Stand up and plank.",
        "Lunging across the room, grab the red block.",
        "Kick the ball after twisting.",
        "Look at the red block and lunge.",
        "Follow the line, then plank.",
        "Put the red block in the box, then twist.",
        "She lunges, then wave hello.",
        "Do not wave, plank now.",
        "Never kick, twist now.",
        "Do not kick, lunge now.",
        "No, plank and wave hello.",
    ]:
        assert _skills(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _skills("Walk to the red block.") == ["walk_toward"]
    assert _skills("Wave hello.") == ["wave"]
    assert _skills("Kick the ball.") == ["walk_toward", "kick"]
    assert _skills("Do not plank, wave hello.") == ["wave"]
    assert _skills("Wave hello without twisting.") == ["wave"]
    assert _skills("Grab the red block, never lunge.") == ["walk_toward", "grab"]
    assert _skills("Do not do a plank, kick the ball.") == ["walk_toward", "kick"]
    assert _skills("Do not ever twist, wave hello.") == ["wave"]


def test_stop_still_wins():
    assert _skills("Stop twisting.") == ["stop"]
