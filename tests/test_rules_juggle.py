"""A juggle instruction must not plan only the supported half.

No catalog skill can express it: detect/look_at/walk_toward/follow_line/
grab/release/kick/wave/stand_up/stop take no such argument. Before the
fix a compound instruction planned only the supported action, so the
episode reported success for work that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _skills(text):
    return [c.skill for c in RulesPlanner().plan(text, Observation(t=0.0, frame=0), [])]


def test_rules_juggle_instructions_have_no_plan():
    for text in [
        "Juggle the red block and wave hello.",
        "Juggle, then kick the ball.",
        "Wave hello and juggle.",
        "Stand up and juggle.",
        "Juggling, grab the red block.",
        "Kick the ball after juggling.",
        "Look at the red block and juggle.",
        "Follow the line, then juggle.",
        "Put the red block in the box, then juggle.",
        "She juggles, then wave hello.",
        "Do not grab, juggle the balls.",
        "Never wave, juggle now.",
        "Do not wave, juggle now.",
        "No, juggle and wave hello.",
    ]:
        assert _skills(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _skills("Walk to the red block.") == ["walk_toward"]
    assert _skills("Wave hello.") == ["wave"]
    assert _skills("Kick the ball.") == ["walk_toward", "kick"]
    assert _skills("Do not juggle, wave hello.") == ["wave"]
    assert _skills("Wave hello without juggling.") == ["wave"]
    assert _skills("Grab the red block, never juggle.") == ["walk_toward", "grab"]
    assert _skills("Do not ever juggle, wave hello.") == ["wave"]


def test_stop_still_wins():
    assert _skills("Stop juggling.") == ["stop"]
