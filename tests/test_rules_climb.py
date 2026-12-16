"""A climb instruction must not plan the plain action.

No whitelist skill climbs: wave/walk_toward/grab/kick/follow_line/
stand_up take no climb argument. Before the fix, "Climb onto the box
and wave hello." planned [wave] and "Climb the box, then kick the
ball." planned [walk_toward, kick], so the episode reported success
for a climb that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_climb_instructions_have_no_plan():
    for text in [
        "Climb onto the box and wave hello.",
        "Climb the box, then kick the ball.",
        "Wave hello and climb onto the box.",
        "Stand up and climb.",
        "Climbing onto the box, grab the red block.",
        "Kick the ball after climbing.",
        "Look at the red block and climb.",
        "Grab the red block while climbing.",
        "Follow the line, then climb.",
        "Put the red block in the box, then climb.",
        "Climbed onto the box, wave hello.",
        "She climbs, then wave hello.",
        "Climb up the box and wave hello.",
        "Climb over the box and grab the red block.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not climb, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without climbing.") == [("wave", {})]
    assert _plan("Grab the red block, never climb.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No climbing, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not climb onto the box, kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop climbing.") == [("stop", {})]
