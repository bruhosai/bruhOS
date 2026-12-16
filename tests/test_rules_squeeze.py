"""A squeeze instruction must not plan the plain action.

No whitelist skill compresses a target: wave/walk_toward/grab/kick/
follow_line/stand_up take no squeeze/grip-force argument, and grab picks
up and holds without squeezing. Before the fix, "Squeeze the ball and
wave hello." planned [wave] and "Squeeze the red block and hold it."
planned [walk_toward, grab], so the episode reported success for a
squeeze that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_squeeze_instructions_have_no_plan():
    for text in [
        "Squeeze the ball and wave hello.",
        "Squeeze the red block, then wave hello.",
        "Wave hello and squeeze the ball.",
        "Stand up and squeeze the ball.",
        "Squeezing the ball, grab the red block.",
        "Kick the ball after squeezing it.",
        "Look at the red block and squeeze it.",
        "Grab the red block while squeezing the ball.",
        "Follow the line, then squeeze the ball.",
        "Put the red block in the box, then squeeze the ball.",
        "Squeezed the ball, wave hello.",
        "She squeezes the ball, then wave hello.",
        "Squeeze the ball, then kick it.",
        "Squeeze the red block and hold it.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not squeeze the ball, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without squeezing the ball.") == [("wave", {})]
    assert _plan("Grab the red block, never squeeze it.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No squeezing, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not squeeze the ball, kick it.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop squeezing the ball.") == [("stop", {})]
