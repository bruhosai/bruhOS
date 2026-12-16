"""A pull/drag instruction must not plan the plain action.

No whitelist skill hauls a target along the ground: wave/walk_toward/grab/
kick/follow_line/stand_up take no pull or drag argument, and grab alone does
not move the target. Before the fix, "Pull the box and wave hello." planned
[wave] and "Drag the red block, then wave hello." planned [wave], so the
episode reported success for a pull/drag that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_pull_drag_instructions_have_no_plan():
    for text in [
        "Pull the box and wave hello.",
        "Drag the red block, then wave hello.",
        "Wave hello and pull the box.",
        "Stand up and drag the line.",
        "Pulling the box, grab the red block.",
        "Kick the ball after dragging it.",
        "Look at the red block and pull it.",
        "Grab the red block while dragging the box.",
        "Follow the line, then pull the box.",
        "Put the red block in the box, then drag it.",
        "Pulled the box, wave hello.",
        "She drags the line, then wave hello.",
        "Drag the ball over, then kick it.",
        "Pull the red block toward you and grab it.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not pull the box, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without dragging the box.") == [("wave", {})]
    assert _plan("Grab the red block, never pull it.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No dragging, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not drag the ball, kick it.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop pulling the box.") == [("stop", {})]
