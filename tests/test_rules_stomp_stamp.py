"""A stomp/stamp instruction must not plan the plain action.

No whitelist skill stomps or stamps a foot: wave/walk_toward/grab/kick/
follow_line/stand_up take no stomp/stamp argument (kick only takes a foot,
for kicking). Before the fix, "Stomp and wave hello." planned [wave] and
"Stamp your foot, then kick the ball." planned [walk_toward, kick], so the
episode reported success for a stomp/stamp that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_stomp_stamp_instructions_have_no_plan():
    for text in [
        "Stomp and wave hello.",
        "Stamp your foot, then kick the ball.",
        "Wave hello and stomp.",
        "Stand up and stamp your foot.",
        "Stomping, grab the red block.",
        "Kick the ball after stamping your foot.",
        "Look at the red block and stomp.",
        "Grab the red block while stomping.",
        "Follow the line, then stamp your foot.",
        "Put the red block in the box, then stomp.",
        "Stomped, wave hello.",
        "Stamped your foot, wave hello.",
        "Stomp your feet and wave hello.",
        "Stamp both feet, then wave hello.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not stomp, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without stamping.") == [("wave", {})]
    assert _plan("Grab the red block, never stamp.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No stomping, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not stamp, wave hello.") == [("wave", {})]
    assert _plan("Without stomping, kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop stomping.") == [("stop", {})]
