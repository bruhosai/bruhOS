"""Outcome details use the singular for a count of one.

On base, ``detect`` with one visible object reported ``"1 objects"`` and
``follow_line(steps=1)`` reported ``"followed 1 steps"``. The dashboard
already singularizes its counts (``1 skill step``); the skill details sealed
into traces and printed by the CLI should do the same, while 0 and 2+ keep
the plural.
"""

from bruhos.body.base import Body
from bruhos.schemas import Detection, Imu, LineReading, Observation, SkillCall, Status
from bruhos.sim.kinematic import SimBody, World
from bruhos.skills import SkillContext, run_skill


class ObjectsBody(Body):
    name = "objects"

    def __init__(self, n):
        self.n = n

    def observe(self):
        return Observation(t=0.0, frame=0, imu=Imu(), line=LineReading(),
                           objects=[Detection("block", "red")] * self.n)

    def act(self, primitive):
        return True

    def halt(self):
        pass


def test_detect_singularizes_one_object():
    assert run_skill(SkillContext(ObjectsBody(1)), SkillCall("detect")).detail == "1 object"
    assert run_skill(SkillContext(ObjectsBody(0)), SkillCall("detect")).detail == "0 objects"
    assert run_skill(SkillContext(ObjectsBody(2)), SkillCall("detect")).detail == "2 objects"


def test_follow_line_singularizes_one_step():
    for steps, detail in [(0, "followed 0 steps"), (1, "followed 1 step"),
                          (2, "followed 2 steps")]:
        body = SimBody(World.tabletop(line_m=0.6))
        out = run_skill(SkillContext(body), SkillCall("follow_line", {"steps": steps}))
        assert out.status is Status.OK
        assert out.detail == detail


def test_follow_line_budget_message_singularizes_one_step():
    body = SimBody(World.tabletop(line_m=0.6))
    out = run_skill(SkillContext(body, max_steps=1),
                    SkillCall("follow_line", {"steps": 20}))
    assert out.status is Status.FAILED
    assert out.detail == "step budget used after 1 step"
