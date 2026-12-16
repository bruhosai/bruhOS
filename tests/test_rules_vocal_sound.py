"""A laugh/sing/whistle/hum instruction must not plan the plain action.

No whitelist skill makes a sound: there is no speak/sing/laugh skill and
wave/walk_toward/grab/kick/follow_line/stand_up take no vocal argument.
Before the fix, "Laugh and wave hello." planned [wave] and the episode
reported success for a laugh that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_vocal_sound_instructions_have_no_plan():
    for text in [
        "Laugh and wave hello.",
        "Sing, then walk to the red block.",
        "Wave hello and whistle.",
        "Hum and wave hello.",
        "Stand up and laugh.",
        "Laughing, grab the red block.",
        "Kick the ball after singing.",
        "Look at the red block and hum.",
        "Grab the red block while humming.",
        "Follow the line, then whistle.",
        "Put the red block in the box, then laugh.",
        "Whistling, wave hello.",
        "Singing, kick the ball.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not laugh, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without singing.") == [("wave", {})]
    assert _plan("Grab the red block, never whistle.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No humming, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not sing, wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop laughing.") == [("stop", {})]
