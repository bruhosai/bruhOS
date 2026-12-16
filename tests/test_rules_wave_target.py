"""A wave/greeting named for a target must face that target first.

The rules planner used to drop the named target entirely: "Wave at the red
block." planned a bare ``wave`` and reported success even when the block was
behind the robot -- or not in the world at all.
"""

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import Observation
from bruhos.sim.kinematic import SimBody, World, WorldObject


def _plan(text):
    return [(c.skill, c.args) for c in RulesPlanner().plan(text, Observation(0.0, 1), [])]


def test_wave_at_named_target_faces_it_first():
    assert _plan("Wave at the red block.") == [
        ("look_at", {"target": "red_block"}), ("wave", {})]
    assert _plan("Greet the yellow ball.") == [
        ("look_at", {"target": "yellow_ball"}), ("wave", {})]
    assert _plan("Say hi to the box.") == [
        ("look_at", {"target": "box"}), ("wave", {})]


def test_targetless_greeting_still_just_waves():
    assert _plan("Wave hello.") == [("wave", {})]
    assert _plan("Say hi to me.") == [("wave", {})]
    assert _plan("Wave.") == [("wave", {})]


def test_wave_at_target_behind_robot_turns_to_face_it():
    body = SimBody(World(objects=[WorldObject("block", "red", -0.6, 0.0)]))
    ep = Runtime(body, RulesPlanner()).run("Wave at the red block.")
    assert ep.success, ep.end_reason
    assert body.world.events == ["wave"]
    _, bearing = body.world.relative(body.world.objects[0])
    assert abs(bearing) <= 8.0


def test_wave_at_absent_target_does_not_report_success():
    body = SimBody(World(objects=[WorldObject("block", "red", 0.6, 0.0)]))
    ep = Runtime(body, RulesPlanner()).run("Wave at the purple block.")
    assert not ep.success
    assert "wave" not in body.world.events
