"""A press instruction must not plan the plain action.

No whitelist skill presses a target: wave/walk_toward/grab/kick/
follow_line/stand_up take no press argument. Before the fix, "Press the
red block and wave hello." planned [wave] and "Press the ball, then kick
it." planned [walk_toward, kick], so the episode reported success for a
press that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_press_instructions_have_no_plan():
    for text in [
        "Press the red block and wave hello.",
        "Press the ball, then kick it.",
        "Wave hello and press the box.",
        "Stand up and press the line.",
        "Pressing the box, grab the red block.",
        "Kick the ball after pressing it.",
        "Look at the red block and press it.",
        "Grab the red block while pressing the box.",
        "Follow the line, then press the box.",
        "Put the red block in the box, then press it.",
        "Pressed the box, wave hello.",
        "She presses the line, then wave hello.",
        "Press down on the box and wave hello.",
        "Press against the red block and grab it.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not press the box, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without pressing the box.") == [("wave", {})]
    assert _plan("Grab the red block, never press it.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No pressing, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not press the ball, kick it.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop pressing the box.") == [("stop", {})]
