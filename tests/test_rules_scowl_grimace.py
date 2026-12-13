"""A scowl/grimace instruction must not plan the plain action.

No whitelist skill makes a facial expression: wave takes no expression
argument; walk_toward/grab/kick/follow_line/stand_up cannot scowl or
grimace either. Before the fix, "Scowl and wave hello." planned [wave]
and "Grimace, then kick the ball." planned [walk_toward, kick], so the
episode reported success for a scowl/grimace that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_scowl_grimace_instructions_have_no_plan():
    for text in [
        "Scowl and wave hello.",
        "Grimace, then kick the ball.",
        "Wave hello and scowl.",
        "Stand up and grimace.",
        "Scowling, grab the red block.",
        "Kick the ball after grimacing.",
        "Look at the red block and scowl.",
        "Grab the red block while grimacing.",
        "Follow the line, then scowl.",
        "Put the red block in the box, then grimace.",
        "Scowled, wave hello.",
        "Grimaced, wave hello.",
        "Scowl at the red block and wave hello.",
        "Grimace and follow the line.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not scowl, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without grimacing.") == [("wave", {})]
    assert _plan("Grab the red block, never grimace.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No scowling, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not grimace, wave hello.") == [("wave", {})]
    assert _plan("Without scowling, kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop scowling.") == [("stop", {})]
