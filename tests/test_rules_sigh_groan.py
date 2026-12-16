"""A sigh/groan instruction must not plan the plain action.

No whitelist skill sighs or groans: wave/walk_toward/grab/kick/
follow_line/stand_up take no sigh argument. Before the fix, "Sigh and
wave hello." planned [wave] and the episode reported success for a
sigh that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_sigh_groan_instructions_have_no_plan():
    for text in [
        "Sigh and wave hello.",
        "Groan, then walk to the red block.",
        "Wave hello and sigh.",
        "Groan and wave hello.",
        "Stand up and sigh.",
        "Sighing, grab the red block.",
        "Kick the ball after groaning.",
        "Look at the red block and groan.",
        "Grab the red block while sighing.",
        "Follow the line, then sigh.",
        "Put the red block in the box, then groan.",
        "Groaning, wave hello.",
        "Sighed, kick the ball.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not sigh, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without groaning.") == [("wave", {})]
    assert _plan("Grab the red block, never groan.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No sighing, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not groan, wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop groaning.") == [("stop", {})]
