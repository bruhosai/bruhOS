"""walk_toward must rescan toward the side the target was last seen on.

Reproduced on base with a red block at (0.15, -0.05) and stop_distance_m=0.03:
the robot approaches with the block on its right (last bearing -9.3 deg), steps
forward, and the block leaves the right edge of the 35 deg field of view. The
rescan always turned left, so reacquiring a target just outside the right edge
took 19 turn_left primitives (almost a full revolution, ending at heading 270)
instead of turning right toward it.
"""

from bruhos.schemas import SkillCall, Status
from bruhos.sim.kinematic import SimBody, World, WorldObject
from bruhos.skills import SkillContext, run_skill


def test_walk_toward_rescans_right_for_a_target_lost_on_the_right():
    world = World(objects=[WorldObject("block", "red", 0.15, -0.05)])
    body = SimBody(world)
    acts: list[str] = []
    orig_act = body.act

    def counting_act(primitive: str) -> bool:
        acts.append(primitive)
        return orig_act(primitive)

    body.act = counting_act
    out = run_skill(
        SkillContext(body, max_steps=120),
        SkillCall("walk_toward", {"target": "red_block", "stop_distance_m": 0.03}),
    )
    assert out.status is Status.OK
    # Base took 19 turn_left primitives to reacquire; turning toward the last
    # seen side needs only a couple of turn_right primitives and no left scan.
    assert acts.count("turn_left") == 0
    assert acts.count("turn_right") <= 3
