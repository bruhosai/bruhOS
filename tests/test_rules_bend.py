"""A bend instruction must not plan the plain action.

No whitelist skill bends the waist or knees: wave/walk_toward/grab/kick/
follow_line/stand_up/release take no bend argument, and stand_up only
recovers to upright. Before the fix, "Bend down and wave hello."
planned [wave] and "Bending down, grab the red block." planned
[walk_toward, grab], so the episode reported success for a bend that
never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_bend_instructions_have_no_plan():
    for text in [
        "Bend down and wave hello.",
        "Bend over, then wave hello.",
        "Wave hello and bend your knees.",
        "Stand up and bend down.",
        "Bending down, grab the red block.",
        "Kick the ball after bending down.",
        "Look at the red block and bend toward it.",
        "Grab the red block while bending down.",
        "Follow the line, then bend down.",
        "Put the red block in the box, then bend down.",
        "She bends down, then wave hello.",
        "Bend down, then drop it.",
        "Hold the red block and bend down.",
        "Never wave, bend down and grab the red block.",
        "Without bending first, bend down and wave hello.",
        "Bend forward and kick the ball.",
    ]:
        assert _plan(text) == [], text


def test_plain_negated_and_noun_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not bend down, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without bending down.") == [("wave", {})]
    assert _plan("Grab the red block, never bend down.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No bending, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not ever bend down, wave hello.") == [("wave", {})]
    assert _plan("Walk around the bend and wave hello.") == [("wave", {})]
    assert _plan("Grab the bent red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]


def test_stop_still_wins():
    assert _plan("Stop bending down.") == [("stop", {})]
