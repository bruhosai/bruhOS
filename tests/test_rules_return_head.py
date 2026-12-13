from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody


def _plan(instruction, holding=None):
    obs = Observation(t=0, frame=0, holding=holding)
    return [(c.skill, c.args.get("target")) for c in RulesPlanner().plan(instruction, obs, [])]


def test_return_head_proceed_navigation_plans_walk():
    assert _plan("Return to the box.") == [("walk_toward", "box")]
    assert _plan("Return back to the box.") == [("walk_toward", "box")]
    assert _plan("Head to the box.") == [("walk_toward", "box")]
    assert _plan("Head over to the green block.") == [("walk_toward", "green_block")]
    assert _plan("Proceed to the box.") == [("walk_toward", "box")]
    assert _plan("Return to the red block.") == [("walk_toward", "red_block")]


def test_return_delivery_plans_the_five_steps():
    assert _plan("Return the red block to the box.") == [
        ("detect", "red_block"), ("walk_toward", "red_block"), ("grab", None),
        ("walk_toward", "box"), ("release", None)]


def test_return_it_to_the_box_while_holding_walks_and_releases():
    assert _plan("Return it to the box.", holding="red_block") == [
        ("walk_toward", "box"), ("release", None)]


def test_head_phrases_do_not_steal_look_instructions():
    assert _plan("Turn your head to the red block.") == [("look_at", "red_block")]
    assert _plan("Look at the red block.") == [("look_at", "red_block")]


def test_return_without_a_destination_still_has_no_plan():
    assert _plan("Return the red block.") == []


def test_existing_walk_and_delivery_plans_are_unchanged():
    assert _plan("Walk to the box.") == [("walk_toward", "box")]
    assert _plan("Move the red block to the box.") == [
        ("detect", "red_block"), ("walk_toward", "red_block"), ("grab", None),
        ("walk_toward", "box"), ("release", None)]


def test_return_to_the_box_runs_in_the_sim():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Return to the box.")
    assert ep.success, ep.end_reason


def test_return_the_red_block_to_the_box_runs_in_the_sim():
    body = SimBody()
    ep = Runtime(body, RulesPlanner()).run("Return the red block to the box.")
    assert ep.success, ep.end_reason
    assert "in_box:red_block" in body.world.events
