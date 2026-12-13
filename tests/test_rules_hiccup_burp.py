"""A hiccup/burp instruction must not plan the plain action.

No whitelist skill makes a bodily sound: wave/walk_toward/grab/kick/
follow_line/stand_up take no sound argument. Before the fix, "Hiccup and
wave hello." planned [wave] and the episode reported success for a
hiccup that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_hiccup_burp_instructions_have_no_plan():
    for text in [
        "Hiccup and wave hello.",
        "Burp, then walk to the red block.",
        "Wave hello and hiccup.",
        "Burp and wave hello.",
        "Stand up and hiccup.",
        "Hiccuping, grab the red block.",
        "Kick the ball after burping.",
        "Look at the red block and burp.",
        "Grab the red block while hiccupping.",
        "Follow the line, then burp.",
        "Put the red block in the box, then hiccup.",
        "Burping, wave hello.",
        "Hiccups, kick the ball.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not burp, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without hiccuping.") == [("wave", {})]
    assert _plan("Grab the red block, never hiccup.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No burping, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not hiccup, wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop hiccuping.") == [("stop", {})]
