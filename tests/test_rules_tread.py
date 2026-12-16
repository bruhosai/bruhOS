"""A tread instruction must not plan the plain action.

No whitelist skill treads/steps onto a target: wave/walk_toward/grab/kick/
follow_line/stand_up take no tread argument. Before the fix, "Tread on the
red block and wave hello." planned [wave] and "Tread on the ball, then kick
it." planned [walk_toward, kick], so the episode reported success for a
tread that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_tread_instructions_have_no_plan():
    for text in [
        "Tread on the red block and wave hello.",
        "Tread on the ball, then kick it.",
        "Wave hello and tread on the box.",
        "Stand up and tread on the line.",
        "Treading on the box, grab the red block.",
        "Kick the ball after treading on it.",
        "Look at the red block and tread on it.",
        "Grab the red block while treading on the box.",
        "Follow the line, then tread on the box.",
        "Put the red block in the box, then tread on it.",
        "Trod on the box, wave hello.",
        "She treads on the line, then wave hello.",
        "Tread over the box and wave hello.",
        "Tread upon the red block and grab it.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not tread on the box, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without treading on the box.") == [("wave", {})]
    assert _plan("Grab the red block, never tread on it.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No treading, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not tread on the ball, kick it.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop treading on the box.") == [("stop", {})]
