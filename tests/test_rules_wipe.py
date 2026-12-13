"""A wipe instruction must not plan the plain action.

No whitelist skill wipes a surface or object: wave/walk_toward/grab/
kick/follow_line/stand_up/release take no wipe argument, and grab/hold
only hold while release lets go. Before the fix, "Wipe the table and
wave hello." planned [wave] and "Wiping the box, grab the red block."
planned [walk_toward, grab], so the episode reported success for a
wiping that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_wipe_instructions_have_no_plan():
    for text in [
        "Wipe the table and wave hello.",
        "Wipe the box, then wave hello.",
        "Wave hello and wipe the table.",
        "Stand up and wipe the table.",
        "Wiping the box, grab the red block.",
        "Kick the ball after wiping the table.",
        "Look at the red block and wipe the table.",
        "Grab the red block while wiping the box.",
        "Follow the line, then wipe the table.",
        "Put the red block in the box, then wipe the table.",
        "Wiped the table, wave hello.",
        "She wipes the table, then wave hello.",
        "Wipe the table, then drop it.",
        "Hold the red block and wipe the table.",
        "Never wave, wipe the table and grab the red block.",
        "Without wiping it first, wipe the table and wave hello.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not wipe the table, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without wiping the table.") == [("wave", {})]
    assert _plan("Grab the red block, never wipe the table.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No wiping, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not ever wipe the table, wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop wiping the table.") == [("stop", {})]
