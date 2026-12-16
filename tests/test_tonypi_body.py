"""TonyPi primitives must not run while the robot is fallen.

The sim body refuses every primitive except stand_up_front/stand_up_back
while fallen; the TonyPi body ran its action groups unconditionally, so a
direct ``act("forward")`` (or a skill that had not just observed) would walk
a robot that is lying on the floor.
"""

import threading

from bruhos.body.tonypi import TonyPiBody
from bruhos.schemas import Imu


class FakeAgc:
    def __init__(self):
        self.ran = []

    def runActionGroup(self, group, **kw):
        self.ran.append(group)


class FakeImu:
    def __init__(self, fallen):
        self.fallen = fallen

    def read(self):
        return Imu(fallen=self.fallen, fell_forward=True if self.fallen else None)


class BrokenImu:
    def read(self):
        raise OSError("i2c glitch")


def _body(imu):
    body = TonyPiBody.__new__(TonyPiBody)
    body.actions = {"forward": "go_forward", "wave": "wave",
                    "stand_up_front": "stand_up_front", "stand_up_back": "stand_up_back"}
    body.agc = FakeAgc()
    body.action_path = None
    body._lock = threading.Lock()
    body._halted = threading.Event()
    body.holding = None
    body.imu = imu
    return body


def test_fallen_robot_refuses_motion_primitives():
    body = _body(FakeImu(fallen=True))
    assert not body.act("forward")
    assert not body.act("wave")
    assert body.agc.ran == []


def test_fallen_robot_may_still_stand_up():
    body = _body(FakeImu(fallen=True))
    assert body.act("stand_up_front")
    assert body.agc.ran == ["stand_up_front"]


def test_upright_robot_runs_primitives():
    body = _body(FakeImu(fallen=False))
    assert body.act("forward")
    assert body.agc.ran == ["go_forward"]


def test_unreadable_imu_does_not_clear_motion():
    body = _body(BrokenImu())
    assert not body.act("forward")
    assert body.act("stand_up_back")
    assert body.agc.ran == ["stand_up_back"]


def test_no_imu_keeps_previous_behaviour():
    body = _body(None)
    assert body.act("forward")
    assert body.agc.ran == ["go_forward"]
