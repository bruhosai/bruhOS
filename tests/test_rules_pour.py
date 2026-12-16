"""A pour instruction must not plan the plain action.

No whitelist skill pours a liquid: wave/walk_toward/grab/kick/
follow_line/stand_up/release take no pour/tilt argument, and release
lets go of a held object instead of pouring its contents. Before the
fix, "Pour the water and wave hello." planned [wave] and "Pouring the
water, grab the red block." planned [walk_toward, grab], so the episode
reported success for a pour that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_pour_instructions_have_no_plan():
    for text in [
        "Pour the water and wave hello.",
        "Pour the water into the box, then wave hello.",
        "Wave hello and pour the water.",
        "Stand up and pour the water.",
        "Pouring the water, grab the red block.",
        "Kick the ball after pouring the water.",
        "Look at the red block and pour the water.",
        "Grab the red block while pouring the water.",
        "Follow the line, then pour the water.",
        "Put the red block in the box, then pour the water.",
        "Poured the water, wave hello.",
        "She pours the water, then wave hello.",
        "Pour the water, then drop it.",
        "Hold the red block and pour the water.",
        "Never wave, pour the water and grab the red block.",
        "Without pouring it first, pour the water and wave hello.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not pour the water, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without pouring the water.") == [("wave", {})]
    assert _plan("Grab the red block, never pour the water.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No pouring, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not ever pour the water, wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop pouring the water.") == [("stop", {})]
