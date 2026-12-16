"""A somersault/tumble instruction must not plan only the supported half.

No catalog skill can express it: detect/look_at/walk_toward/follow_line/
grab/release/kick/wave/stand_up/stop take no such argument. Before the
fix a compound instruction planned only the supported action, so the
episode reported success for work that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _skills(text):
    return [c.skill for c in RulesPlanner().plan(text, Observation(t=0.0, frame=0), [])]


def test_rules_somersault_tumble_instructions_have_no_plan():
    for text in [
        "Do a somersault and wave hello.",
        "Tumble, then kick the ball.",
        "Wave hello and do a somersault.",
        "Stand up and tumble.",
        "Somersaulting across the room, grab the red block.",
        "Kick the ball after tumbling.",
        "Look at the red block and somersault.",
        "Follow the line, then tumble.",
        "Put the red block in the box, then somersault.",
        "She somersaults, then wave hello.",
        "Do not wave, somersault now.",
        "Do not kick, somersault now.",
        "Never wave, tumble now.",
        "No, somersault and wave hello.",
        "No, do a somersault and wave hello.",
    ]:
        assert _skills(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _skills("Walk to the red block.") == ["walk_toward"]
    assert _skills("Wave hello.") == ["wave"]
    assert _skills("Kick the ball.") == ["walk_toward", "kick"]
    assert _skills("Do not somersault, wave hello.") == ["wave"]
    assert _skills("Wave hello without tumbling.") == ["wave"]
    assert _skills("Grab the red block, never tumble.") == ["walk_toward", "grab"]
    assert _skills("Do not do a somersault, kick the ball.") == ["walk_toward", "kick"]
    assert _skills("No somersault, wave hello.") == ["wave"]
    assert _skills("Do not ever somersault, wave hello.") == ["wave"]


def test_stop_still_wins():
    assert _skills("Stop tumbling.") == ["stop"]
