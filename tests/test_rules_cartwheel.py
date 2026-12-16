"""A cartwheel instruction must not plan the plain action.

No whitelist skill cartwheels: wave/walk_toward/grab/kick/follow_line/
stand_up take no cartwheel argument. Before the fix, "Do a cartwheel and
wave hello." planned [wave] and "Cartwheel, then kick the ball." planned
[walk_toward, kick], so the episode reported success for a cartwheel that
never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_cartwheel_instructions_have_no_plan():
    for text in [
        "Do a cartwheel and wave hello.",
        "Cartwheel, then kick the ball.",
        "Wave hello and do a cartwheel.",
        "Stand up and cartwheel.",
        "Cartwheeling across the room, grab the red block.",
        "Kick the ball after cartwheeling.",
        "Look at the red block and cartwheel.",
        "Grab the red block while cartwheeling.",
        "Follow the line, then cartwheel.",
        "Put the red block in the box, then cartwheel.",
        "Cartwheeled once, wave hello.",
        "She cartwheels, then wave hello.",
        "Do two cartwheels and wave hello.",
        "Cartwheel to the red block and wave.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not cartwheel, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without cartwheeling.") == [("wave", {})]
    assert _plan("Grab the red block, never cartwheel.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No cartwheeling, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not do a cartwheel, kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop cartwheeling.") == [("stop", {})]
