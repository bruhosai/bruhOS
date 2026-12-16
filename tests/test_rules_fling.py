"""Rules planner: "fling <object> into the box" plans the put-in-box."""

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas.obs import Detection, Observation
from bruhos.sim.kinematic import SimBody


def _plan(instruction, *, container="box", holding=None):
    objects = [Detection(label="block", color="red")]
    if container is not None:
        objects.append(Detection(label=container))
    obs = Observation(t=0.0, frame=0, objects=objects, holding=holding)
    return RulesPlanner().plan(instruction, obs, [])


def _into_box(plan, container="box"):
    assert [call.skill for call in plan] == [
        "detect",
        "walk_toward",
        "grab",
        "walk_toward",
        "release",
    ]
    assert plan[0].args == {"target": "red_block"}
    assert plan[1].args == {"target": "red_block"}
    assert plan[3].args == {"target": "box"}


@pytest.mark.parametrize("container", ["box", "bin", "basket"])
def test_fling_into_container_plans_put_in_box(container):
    _into_box(_plan(f"Fling the red block into the {container}.", container=container), container)


def test_fling_while_holding_walks_to_box_and_releases():
    plan = _plan("Fling the red block into the box.", holding="red_block")
    assert [call.skill for call in plan] == ["walk_toward", "release"]
    assert plan[0].args == {"target": "box"}


def test_fling_episode_puts_block_in_box():
    body = SimBody()
    episode = Runtime(body, RulesPlanner()).run("Fling the red block into the box.")
    assert episode.success, episode.end_reason
    assert "in_box:red_block" in body.world.events


def test_fling_without_box_returns_no_plan():
    assert _plan("Fling the red block.", container=None) == []
