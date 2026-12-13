"""A shake instruction must not plan the plain action.

No whitelist skill shakes a target or the body: wave/walk_toward/grab/kick/
follow_line/stand_up take no shake argument. Before the fix, "Shake the box
and wave hello." planned [wave] and "Shake the ball, then kick it." planned
[walk_toward, kick], so the episode reported success for a shake that never
happened. A handshake ("shake hands") is a separate gesture and is not
matched here.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_shake_instructions_have_no_plan():
    for text in [
        "Shake the box and wave hello.",
        "Shake the ball, then kick it.",
        "Wave hello and shake the box.",
        "Stand up and shake the line.",
        "Shaking the box, grab the red block.",
        "Kick the ball after shaking it.",
        "Look at the red block and shake it.",
        "Grab the red block while shaking the box.",
        "Follow the line, then shake the box.",
        "Put the red block in the box, then shake it.",
        "Shook the box, wave hello.",
        "She shakes the line, then wave hello.",
        "Shake your head and wave hello.",
        "Shake the red block vigorously, then grab it.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not shake the box, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without shaking the box.") == [("wave", {})]
    assert _plan("Grab the red block, never shake it.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No shaking, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not shake the ball, kick it.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop shaking the box.") == [("stop", {})]
