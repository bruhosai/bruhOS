"""A thumbs-up/curtsy/high-five/fist-bump instruction must not plan the plain action.

wave is the only expressive whitelist skill and it takes no gesture
argument; walk_toward/grab/kick/follow_line/stand_up cannot give a thumbs
up or down, curtsy, high-five, or fist-bump either. Before the fix,
"Give a thumbs up and wave hello." planned [wave] and the episode
reported success for a thumbs-up that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_approval_gesture_instructions_have_no_plan():
    for text in [
        "Give a thumbs up and wave hello.",
        "Thumbs down, then walk to the red block.",
        "Wave hello and give a thumbs-up.",
        "Curtsy and wave hello.",
        "Stand up and curtsy.",
        "Curtsey, then grab the red block.",
        "Kick the ball after curtsying.",
        "High five me and wave hello.",
        "Give me a high-five, then kick the ball.",
        "Look at the red block and give a high five.",
        "Fist bump and grab the red block.",
        "Follow the line, then fist bump.",
        "Put the red block in the box, then thumbs up.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not give a thumbs up, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without a thumbs up.") == [("wave", {})]
    assert _plan("Grab the red block, never curtsy.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No fist bump, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not high-five me, wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop curtsying.") == [("stop", {})]
