"""A before/after instruction naming two target-free actions must plan both,
in the order stated, instead of running whichever single branch matches first
and reporting success."""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody


def _plan(text):
    obs = Observation(t=0.0, frame=0)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_wave_before_kick_plans_both_in_order():
    assert _plan("Wave before you kick.") == [("wave", {}), ("kick", {"foot": "right"})]


def test_kick_after_waving_plans_wave_first():
    assert _plan("Kick after waving.") == [("wave", {}), ("kick", {"foot": "right"})]


def test_stand_up_ordering_both_ways():
    assert _plan("Get up after waving.") == [("wave", {}), ("stand_up", {})]
    assert _plan("Wave after standing up.") == [("stand_up", {}), ("wave", {})]


def test_named_foot_and_follow_line_are_kept():
    assert _plan("Kick with your left foot before you wave.") == [
        ("kick", {"foot": "left"}), ("wave", {})]
    assert _plan("Follow the line before you wave.") == [("follow_line", {}), ("wave", {})]


def test_episode_runs_both_actions_and_succeeds():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Wave before you kick.")
    assert ep.success
    assert body.world.events == ["wave", "kick:right"]


def test_single_and_targeted_instructions_are_unchanged():
    assert _plan("Wave.") == [("wave", {})]
    assert _plan("Kick the ball with your left foot.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "left"})]
    assert _plan("Put the red block in the box.") == [
        ("detect", {"target": "red_block"}), ("walk_toward", {"target": "red_block"}),
        ("grab", {}), ("walk_toward", {"target": "box"}), ("release", {})]
