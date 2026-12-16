"""A squash instruction must not plan the plain action.

No whitelist skill squashes anything: wave/walk_toward/grab/kick/
follow_line/stand_up take no squash argument (grab only picks an object up,
kick only takes a foot, for kicking a ball). Before the fix, "Squash the red
block and wave hello." planned [wave] and "Squash the ball, then kick it."
planned [walk_toward, kick], so the episode reported success for a squash
that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_squash_instructions_have_no_plan():
    for text in [
        "Squash the red block and wave hello.",
        "Squash the ball, then kick it.",
        "Wave hello and squash the can.",
        "Stand up and squash the mat.",
        "Squashing the box, grab the red block.",
        "Kick the ball after squashing the can.",
        "Look at the red block and squash it.",
        "Grab the red block while squashing the mat.",
        "Follow the line, then squash the can.",
        "Put the red block in the box, then squash the can.",
        "Squashed the can, wave hello.",
        "Squashes the can, then wave hello.",
        "Squash the red block flat and wave hello.",
        "Squash the mat and follow the line.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not squash the can, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without squashing the can.") == [("wave", {})]
    assert _plan("Grab the red block, never squash the mat.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No squashing, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not squash anything, kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop squashing.") == [("stop", {})]
