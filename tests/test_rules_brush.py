"""A brush instruction must not plan the plain action.

No whitelist skill brushes anything: wave/walk_toward/grab/kick/
follow_line/stand_up/release take no brush argument. Before the fix,
"Brush the red block and wave hello." planned [wave] and "Brushing
the red block, grab it." planned [walk_toward, grab], so the episode
reported success for brushing that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_brush_instructions_have_no_plan():
    for text in [
        "Brush the red block and wave hello.",
        "Wave hello and brush the red block.",
        "Stand up and brush the floor.",
        "Brushing the red block, grab it.",
        "Kick the ball after brushing the floor.",
        "Look at the red block and brush it.",
        "Grab the red block while brushing it.",
        "Follow the line, then brush the floor.",
        "Put the red block in the box, then brush the floor.",
        "She brushes the red block, then wave hello.",
        "Brush the floor, then drop it.",
        "Hold the red block and brush it.",
        "Never wave, brush the red block and grab it.",
        "Without brushing first, brush the red block and wave hello.",
        "Walk to the red block and brush it.",
        "Brush the floor and kick the ball.",
    ]:
        assert _plan(text) == [], text


def test_plain_negated_and_noun_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not brush the red block, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without brushing anything.") == [("wave", {})]
    assert _plan("Grab the red block, never brush it.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No brushing, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not ever brush the red block, wave hello.") == [("wave", {})]
    assert _plan("Grab the red block next to your brush.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Grab the brushed red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Grab the red block next to your brushes.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]


def test_stop_still_wins():
    assert _plan("Stop brushing the floor.") == [("stop", {})]
