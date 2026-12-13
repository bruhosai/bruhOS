"""Compound instructions naming a target must plan every segment, in order.

Before the fix, "Pick up the red block and wave." matched only the wave
branch and the episode reported success with the pickup never planned.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation


def _plan(text, holding=None):
    obs = Observation(t=0.0, frame=0, holding=holding)
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, obs, [])]


def test_pickup_and_wave_plans_both_in_order():
    assert _plan("Pick up the red block and wave.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {}), ("wave", {})]


def test_wave_and_pickup_plans_both_in_order():
    assert _plan("Wave and pick up the red block.") == [
        ("wave", {}), ("walk_toward", {"target": "red_block"}), ("grab", {})]


def test_walk_and_wave_plans_both():
    assert _plan("Walk to the box and wave.") == [
        ("walk_toward", {"target": "box"}), ("wave", {})]


def test_delivery_and_wave_plans_both():
    assert _plan("Put the red block in the box and wave.") == [
        ("detect", {"target": "red_block"}), ("walk_toward", {"target": "red_block"}),
        ("grab", {}), ("walk_toward", {"target": "box"}), ("release", {}), ("wave", {})]


def test_pickup_and_put_it_in_the_box_does_not_refetch():
    assert _plan("Pick up the red block and put it in the box.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {}),
        ("walk_toward", {"target": "box"}), ("release", {})]


def test_kick_the_ball_and_wave_plans_both():
    assert _plan("Kick the ball and wave.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"}), ("wave", {})]


def test_unplannable_segment_refuses_the_whole_compound():
    assert _plan("Pick up the red block and do a backflip.") == []
    assert _plan("Look at the red and blue blocks.") == []


def test_stop_segment_keeps_priority():
    assert _plan("Stop and pick up the red block.") == [("stop", {})]


def test_single_instructions_unchanged():
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Stop.") == [("stop", {})]
    assert _plan("Put the red block in the box.") == [
        ("detect", {"target": "red_block"}), ("walk_toward", {"target": "red_block"}),
        ("grab", {}), ("walk_toward", {"target": "box"}), ("release", {})]
