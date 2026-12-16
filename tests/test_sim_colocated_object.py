"""An object at the robot's exact position must not vanish depending on heading.

A fall drops the held object at the robot's (x, y). ``World.relative`` then
computed bearing from ``atan2(0, 0) == 0`` minus the absolute heading, so at
heading 90 the dropped block reported bearing -90: outside the FOV in
``observe()`` and outside the grab cone, even though it is at the robot's
feet. At heading 0 the same state was visible and grabbable.
"""

import math

import pytest

from bruhos.sim.kinematic import SimBody, World, WorldObject


@pytest.mark.parametrize("heading", [0.0, 45.0, 90.0, 180.0, 270.0])
def test_colocated_object_has_zero_bearing_at_any_heading(heading):
    world = World(objects=[WorldObject("block", "red", 0.0, 0.0)], heading_deg=heading)
    assert world.relative(world.objects[0]) == (0.0, 0.0)


@pytest.mark.parametrize("heading", [45.0, 90.0, 180.0])
def test_object_dropped_by_a_fall_is_visible_and_grabbable_after_standing(heading):
    r = math.radians(heading)
    world = World(
        objects=[WorldObject("block", "red", 0.08 * math.cos(r), 0.08 * math.sin(r))],
        heading_deg=heading,
    )
    body = SimBody(world, falls_at={1})
    assert body.act("grab")
    assert body.act("forward")  # fall injection drops the held block at the robot
    assert world.fallen and world.holding is None
    assert body.act("stand_up_front" if world.fell_forward else "stand_up_back")
    assert [o.name for o in body.observe().objects] == ["red_block"]
    assert body.act("grab")
    assert world.holding is not None and world.holding.name == "red_block"
