"""Single-primitive skills must not act while the robot is already fallen.

The scan/loop skills (detect, look_at, walk_toward, follow_line) check the IMU before
moving, and the sim body refuses primitives while fallen. The hardware bodies do not:
TonyPiBody.act only checks the halt latch and the action-group mapping, and
ElizaBridgeBody.act only checks halt/closed. So grab/release/kick/wave dispatched to a
fallen robot ran their action group anyway (release even reported OK), after which the
runtime recovered and retried the skill -- executing it twice, once while down.
"""

import pytest

from bruhos.body.base import Body
from bruhos.schemas import Imu, Observation, SkillCall, Status
from bruhos.skills import SkillContext, run_skill


class FallenBody(Body):
    """Fallen, but act() does not refuse -- like the TonyPi / eliza-bridge bodies."""

    name = "fallen_hw"
    turn_step_deg = 15.0

    def __init__(self):
        self.acts: list[str] = []

    def observe(self):
        return Observation(t=0, frame=0, imu=Imu(pitch_deg=80.0, fallen=True, fell_forward=True),
                           holding="red_block")

    def act(self, primitive):
        self.acts.append(primitive)
        return True

    def halt(self):
        pass


@pytest.mark.parametrize("skill,args", [
    ("grab", {}),
    ("release", {}),
    ("kick", {"foot": "left"}),
    ("wave", {}),
])
def test_single_primitive_skills_do_not_act_while_fallen(skill, args):
    body = FallenBody()
    out = run_skill(SkillContext(body), SkillCall(skill, args))
    assert out.status is Status.FALLEN
    assert body.acts == []
