"""A fold instruction must not plan the plain action.

No whitelist skill folds an object or folds the arms/body:
wave/walk_toward/grab/kick/follow_line/stand_up/release take no fold
argument, and grab/hold only hold while release lets go. Before the
fix, "Fold the cloth and wave hello." planned [wave] and "Folding the
cloth, grab the red block." planned [walk_toward, grab], so the episode
reported success for a folding that never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_fold_instructions_have_no_plan():
    for text in [
        "Fold the cloth and wave hello.",
        "Fold the cloth over the box, then wave hello.",
        "Wave hello and fold the cloth.",
        "Stand up and fold your arms.",
        "Folding the cloth, grab the red block.",
        "Kick the ball after folding the cloth.",
        "Look at the red block and fold the cloth.",
        "Grab the red block while folding the cloth.",
        "Follow the line, then fold the cloth.",
        "Put the red block in the box, then fold the cloth.",
        "Folded the cloth, wave hello.",
        "She folds the cloth, then wave hello.",
        "Fold the cloth, then drop it.",
        "Hold the red block and fold the cloth.",
        "Never wave, fold the cloth and grab the red block.",
        "Without folding it first, fold the cloth and wave hello.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not fold the cloth, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without folding the cloth.") == [("wave", {})]
    assert _plan("Grab the red block, never fold the cloth.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No folding, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not ever fold the cloth, wave hello.") == [("wave", {})]


def test_stop_still_wins():
    assert _plan("Stop folding the cloth.") == [("stop", {})]
