import math

from bruhos.sim.kinematic import SimBody, World, WorldObject


def _release(box_xy):
    block = WorldObject("block", "red", 0.0, 0.0)
    objects = [block]
    box = None
    if box_xy is not None:
        box = WorldObject("box", None, box_xy[0], box_xy[1])
        objects.append(box)
    world = World(objects=objects, holding=block)
    body = SimBody(world)
    assert body.act("release")
    return world, block, box


def test_release_over_box_corner_counts_as_in_box():
    # Box centre 0.15 m away at +40 degrees: outside the old 30-degree
    # centre cone, but the drop point (0.08 m ahead) is inside the
    # 0.2 x 0.2 m box footprint, so the block falls into the box.
    box_xy = (0.15 * math.cos(math.radians(40.0)),
              0.15 * math.sin(math.radians(40.0)))
    world, block, box = _release(box_xy)
    assert block.in_box
    assert (block.x, block.y) == (box.x, box.y)
    assert world.events == ["in_box:red_block"]
    assert world.holding is None


def test_release_over_box_side_edge_counts_as_in_box():
    # Drop point (0.08, 0.0) is on the side edge of a box centred at
    # (0.08, 0.10), whose centre bearing is about 51 degrees.
    world, block, box = _release((0.08, 0.10))
    assert block.in_box
    assert (block.x, block.y) == (box.x, box.y)
    assert world.events == ["in_box:red_block"]


def test_release_just_outside_box_footprint_still_drops():
    # Box centred at (0.08, 0.11): the drop point is 0.01 m clear of the
    # footprint, so this stays an ordinary drop.
    world, block, _box = _release((0.08, 0.11))
    assert not block.in_box
    assert (block.x, block.y) == (0.08, 0.0)
    assert world.events == ["drop:red_block"]


def test_release_dead_ahead_box_and_no_box_unchanged():
    world, block, box = _release((0.15, 0.0))
    assert block.in_box
    assert (block.x, block.y) == (box.x, box.y)
    assert world.events == ["in_box:red_block"]

    world, block, _box = _release(None)
    assert not block.in_box
    assert (block.x, block.y) == (0.08, 0.0)
    assert world.events == ["drop:red_block"]
