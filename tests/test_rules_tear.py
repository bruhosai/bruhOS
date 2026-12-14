"""A tear instruction must not plan the plain action.

No whitelist skill tears: wave/walk_toward/grab/kick/follow_line/
stand_up/release take no tear argument. Before the fix, "Tear the
paper and wave hello." planned [wave] and "Tearing the paper, grab
the red block." planned [walk_toward, grab], so the episode reported
success for tearing that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_tear_instructions_have_no_plan():
    for text in [
        "Tear the paper and wave hello.",
        "Wave hello and tear the paper.",
        "Stand up and tear the paper.",
        "Tearing the paper, grab the red block.",
        "Kick the ball after tearing the paper.",
        "Look at the red block and tear the paper.",
        "Grab the red block while tearing the paper.",
        "Follow the line, then tear the paper.",
        "Put the red block in the box, then tear the paper.",
        "She tears the paper, then wave hello.",
        "Tear the paper, then drop it.",
        "Hold the red block and tear the paper.",
        "Never wave, tear the paper and grab the red block.",
        "Without tearing first, tear the paper and wave hello.",
        "Walk to the red block and tear the paper.",
        "Tear the paper and kick the ball.",
        "You tore the paper, now wave hello.",
    ]:
        assert _plan(text) == [], text


def test_plain_negated_and_noun_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not tear the paper, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without tearing.") == [("wave", {})]
    assert _plan("Grab the red block, never tear the paper.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No tearing, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not ever tear the paper, wave hello.") == [("wave", {})]
    assert _plan("Grab the red block next to a tear.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Grab the red block next to the tears.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Grab the tearing red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Wave hello in tears.") == [("wave", {})]
    assert _plan("Wave hello with tears.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop tearing.") == [("stop", {})]
