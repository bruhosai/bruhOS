"""A crush instruction must not plan the plain action.

No whitelist skill crushes anything: wave/walk_toward/grab/kick/
follow_line/stand_up take no crush argument (grab only picks an object up,
kick only takes a foot, for kicking a ball). Before the fix, "Crush the red
block and wave hello." planned [wave] and "Crush the ball, then kick it."
planned [walk_toward, kick], so the episode reported success for a crush
that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_crush_instructions_have_no_plan():
    for text in [
        "Crush the red block and wave hello.",
        "Crush the ball, then kick it.",
        "Wave hello and crush the can.",
        "Stand up and crush the mat.",
        "Crushing the box, grab the red block.",
        "Kick the ball after crushing the can.",
        "Look at the red block and crush it.",
        "Grab the red block while crushing the mat.",
        "Follow the line, then crush the can.",
        "Put the red block in the box, then crush the can.",
        "Crushed the can, wave hello.",
        "Crushes the can, then wave hello.",
        "Crush the red block flat and wave hello.",
        "Crush the mat and follow the line.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not crush the can, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without crushing the can.") == [("wave", {})]
    assert _plan("Grab the red block, never crush the mat.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No crushing, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not crush anything, kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop crushing.") == [("stop", {})]
