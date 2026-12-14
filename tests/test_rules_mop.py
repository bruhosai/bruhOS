"""A mop instruction must not plan the plain action.

No whitelist skill mops or cleans a floor: wave/walk_toward/grab/kick/
follow_line/stand_up/release take no mop argument. Before the fix,
"Mop the floor and wave hello." planned [wave] and "Mopping the
floor, grab the red block." planned [walk_toward, grab], so the
episode reported success for mopping that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_mop_instructions_have_no_plan():
    for text in [
        "Mop the floor and wave hello.",
        "Wave hello and mop the floor.",
        "Stand up and mop the floor.",
        "Mopping the floor, grab the red block.",
        "Kick the ball after mopping the floor.",
        "Look at the red block and mop around it.",
        "Grab the red block while mopping the floor.",
        "Follow the line, then mop the floor.",
        "Put the red block in the box, then mop the floor.",
        "She mops the floor, then wave hello.",
        "Mop the floor, then drop it.",
        "Hold the red block and mop the floor.",
        "Never wave, mop the floor and grab the red block.",
        "Without mopping first, mop the floor and wave hello.",
        "Walk to the red block and mop around it.",
        "Mop the floor and kick the ball.",
    ]:
        assert _plan(text) == [], text


def test_plain_negated_and_noun_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not mop the floor, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without mopping anything.") == [("wave", {})]
    assert _plan("Grab the red block, never mop the floor.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No mopping, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not ever mop the floor, wave hello.") == [("wave", {})]
    assert _plan("Grab the red block next to your mop.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Grab the mopped red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]


def test_stop_still_wins():
    assert _plan("Stop mopping the floor.") == [("stop", {})]
