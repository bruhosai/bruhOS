"""Compound target-free instructions plan every action, in order.

"Wave and kick." used to match only the kick branch (and "Stand up and
wave." only stand_up), execute that one action, and report the episode as
completed -- the other named action never ran. A conjunction made only of
target-free actions is now planned in full; anything with a target keeps
the existing single-action/delivery plans.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.sim.kinematic import SimBody


def _plan(text):
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, SimBody().observe(), [])]


def test_wave_and_kick_plans_both_in_order():
    assert _plan("Wave and kick.") == [("wave", {}), ("kick", {"foot": "right"})]
    assert _plan("Kick with your left foot and then wave hello.") == [
        ("kick", {"foot": "left"}), ("wave", {})]


def test_stand_up_then_wave_and_three_actions():
    assert _plan("Stand up and wave.") == [("stand_up", {}), ("wave", {})]
    assert _plan("Wave and kick and wave.") == [
        ("wave", {}), ("kick", {"foot": "right"}), ("wave", {})]


def test_compound_episode_runs_both_actions():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Wave and kick.")
    assert ep.success, ep.end_reason
    assert body.world.events == ["wave", "kick:right"]


def test_single_and_targeted_instructions_unchanged():
    assert _plan("Wave.") == [("wave", {})]
    assert _plan("Kick the ball with your left foot.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "left"})]
    assert [s for s, _ in _plan("Put the red block in the box.")] == [
        "detect", "walk_toward", "grab", "walk_toward", "release"]
