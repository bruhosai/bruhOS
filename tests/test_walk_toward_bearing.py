"""walk_toward must face a close target before reporting it reached.

Regression: a target already inside ``stop_distance_m`` but near the edge of
the field of view (bearing beyond the grab cone) was reported "reached"
without turning, so the following grab failed "nothing in reach" and the
replan repeated the identical walk/grab failure.
"""

import math

import pytest

from bruhos.brain.adapters.rules import RulesPlanner
from bruhos.runtime import Runtime
from bruhos.schemas import SkillCall, Status
from bruhos.sim.kinematic import SimBody, World, WorldObject
from bruhos.skills import SkillContext, run_skill


def _body(bearing_deg: float, distance_m: float = 0.09) -> SimBody:
    rad = math.radians(bearing_deg)
    world = World(objects=[WorldObject(
        "block", "red", distance_m * math.cos(rad), distance_m * math.sin(rad))])
    return SimBody(world)


@pytest.mark.parametrize("bearing_deg", [30.0, -30.0, 35.0])
def test_close_off_axis_target_is_faced_before_reached(bearing_deg):
    body = _body(bearing_deg)
    ctx = SkillContext(body)
    walk = run_skill(ctx, SkillCall("walk_toward", {"target": "red_block"}))
    assert walk.status is Status.OK
    grab = run_skill(ctx, SkillCall("grab"))
    assert grab.status is Status.OK
    assert body.world.holding is not None
    assert body.world.holding.name == "red_block"


def test_close_on_axis_target_still_reached_without_turning():
    body = _body(5.0)
    walk = run_skill(SkillContext(body), SkillCall("walk_toward", {"target": "red_block"}))
    assert walk.status is Status.OK
    assert body.world.heading_deg == 0.0


def test_pick_up_close_off_axis_block_end_to_end():
    body = _body(30.0)
    ep = Runtime(body, RulesPlanner()).run("Pick up the red block.")
    assert ep.success
    assert body.world.holding is not None
    assert body.world.holding.name == "red_block"
