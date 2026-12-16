"""A catch instruction must not plan the plain action.

No whitelist skill intercepts a moving target: wave/walk_toward/grab/kick/
follow_line/stand_up take no catch argument, and grab picks up a stationary
target after walking to it. Before the fix, "Catch the ball and wave hello."
planned [wave] and "Catch the ball, then kick it." planned
[walk_toward, kick], so the episode reported success for a catch that never
happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_catch_instructions_have_no_plan():
    for text in [
        "Catch the ball and wave hello.",
        "Catch the red block, then wave hello.",
        "Wave hello and catch the ball.",
        "Stand up and catch the ball.",
        "Catching the ball, grab the red block.",
        "Kick the ball after catching it.",
        "Look at the red block and catch it.",
        "Grab the red block while catching the ball.",
        "Follow the line, then catch the ball.",
        "Put the red block in the box, then catch the ball.",
        "Caught the ball, wave hello.",
        "She catches the ball, then wave hello.",
        "Catch the ball, then kick it.",
        "Catch the red block and hold it.",
    ]:
        assert _plan(text) == [], text


def test_plain_negated_and_idiom_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not catch the ball, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without catching the ball.") == [("wave", {})]
    assert _plan("Grab the red block, never catch it.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No catching, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not catch the ball, kick it.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Catch up and wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop catching the ball.") == [("stop", {})]
