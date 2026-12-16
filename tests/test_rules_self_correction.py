"""Spoken self-corrections: the corrected target/command wins, not the superseded one."""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.schemas import Observation

OBS = Observation(t=0.0, frame=0)


def plan(text):
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, OBS, [])]


def test_no_wait_replaces_target():
    assert plan("Pick up the red block, no wait, the blue block.") == [
        ("walk_toward", {"target": "blue_block"}), ("grab", {})]


def test_sorry_color_only_keeps_noun():
    assert plan("Pick up the blue block, sorry, the red one.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]


def test_i_mean_keeps_box_destination():
    assert plan("Put the red block in the box, I mean the blue block.") == [
        ("detect", {"target": "blue_block"}), ("walk_toward", {"target": "blue_block"}),
        ("grab", {}), ("walk_toward", {"target": "box"}), ("release", {})]


def test_actually_replaces_kick_target():
    assert plan("Kick the red ball, actually the blue ball.") == [
        ("walk_toward", {"target": "blue_ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_correction_with_new_verb_replaces_whole_command():
    assert plan("Pick up the red block, no wait, kick the ball.") == [
        ("walk_toward", {"target": "ball", "stop_distance_m": 0.12}),
        ("kick", {"foot": "right"})]


def test_uncorrected_and_apology_prefix_unchanged():
    assert plan("Pick up the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert plan("Sorry, pick up the red block.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
    assert plan("Pick up the red block, sorry.") == [
        ("walk_toward", {"target": "red_block"}), ("grab", {})]
