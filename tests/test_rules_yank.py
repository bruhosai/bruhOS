"""A yank instruction must not plan the plain action.

No whitelist skill pulls a target with a sharp tug: wave/walk_toward/
grab/kick/follow_line/stand_up take no yank/pull-force argument, and
grab picks up and holds without yanking. Before the fix, "Yank the
rope and wave hello." planned [wave] and "Yank the red block and
hold it." planned [walk_toward, grab], so the episode reported
success for a yank that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_yank_instructions_have_no_plan():
    for text in [
        "Yank the rope and wave hello.",
        "Yank the red block, then wave hello.",
        "Wave hello and yank the rope.",
        "Stand up and yank the rope.",
        "Yanking the rope, grab the red block.",
        "Kick the ball after yanking it.",
        "Look at the red block and yank it.",
        "Grab the red block while yanking the rope.",
        "Follow the line, then yank the rope.",
        "Put the red block in the box, then yank the rope.",
        "Yanked the rope, wave hello.",
        "She yanks the rope, then wave hello.",
        "Yank the rope, then kick it.",
        "Yank the red block and hold it.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not yank the rope, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without yanking the rope.") == [("wave", {})]
    assert _plan("Grab the red block, never yank it.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No yanking, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not yank the rope, kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop yanking the rope.") == [("stop", {})]
