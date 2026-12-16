"""A trample instruction must not plan the plain action.

No whitelist skill tramples anything underfoot: wave/walk_toward/grab/kick/
follow_line/stand_up take no trample argument (kick only takes a foot, for
kicking a ball). Before the fix, "Trample the flowers and wave hello."
planned [wave] and "Trample the red block, then kick the ball." planned
[walk_toward, kick], so the episode reported success for a trample that
never happened.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_trample_instructions_have_no_plan():
    for text in [
        "Trample the flowers and wave hello.",
        "Trample the red block, then kick the ball.",
        "Wave hello and trample the flowers.",
        "Stand up and trample the mat.",
        "Trampling the flowers, grab the red block.",
        "Kick the ball after trampling the grass.",
        "Look at the red block and trample it.",
        "Grab the red block while trampling the mat.",
        "Follow the line, then trample the flowers.",
        "Put the red block in the box, then trample the mat.",
        "Trampled the flowers, wave hello.",
        "Tramples the grass, then wave hello.",
        "Trample over the red block and wave hello.",
        "Trample the mat and follow the line.",
    ]:
        assert _plan(text) == [], text


def test_plain_and_negated_instructions_unchanged():
    assert _plan("Walk to the red block.") == [("walk_toward", {"target": "red_block"})]
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]
    assert _plan("Follow the line.") == [("follow_line", {})]
    assert _plan("Do not trample the flowers, wave hello.") == [("wave", {})]
    assert _plan("Wave hello without trampling the flowers.") == [("wave", {})]
    assert _plan("Grab the red block, never trample the mat.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("No trampling, grab the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert _plan("Do not trample anything, kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_stop_still_wins():
    assert _plan("Stop trampling.") == [("stop", {})]
