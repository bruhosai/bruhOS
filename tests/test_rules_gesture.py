"""A bow/salute/nod/shrug/point/handshake instruction must not plan the plain action.

wave is the only expressive whitelist skill and it takes no gesture
argument; walk_toward/grab/kick/follow_line/stand_up cannot bow, salute,
nod, shrug, point, or shake hands either. Before the fix, "Bow and wave
hello." planned [wave] and the episode reported success for a bow that
never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_gesture_instructions_have_no_plan():
    for text in [
        "Bow and wave hello.",
        "Wave while bowing.",
        "Salute then walk to the red block.",
        "Stand up and salute.",
        "Nod and grab the red block.",
        "Kick the ball after nodding.",
        "Shrug and wave hello.",
        "Follow the line, then shrug.",
        "Point at the red block and wave hello.",
        "Point to the red block, then grab it.",
        "Look at the red block and point at it.",
        "Shake hands and wave hello.",
        "Put the red block in the box, then bow.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Walk to the red block, do not bow.") == [
        ("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello without bowing.") == [("wave", {})]
    assert _plan("Grab the red block, never nod.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not point at the box, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Wave hello, never shake hands.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop bowing.") == [("stop", {})]
