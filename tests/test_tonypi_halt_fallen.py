"""halt() must stop motion, not start the upright stand pose on a fallen robot.

The stand action group is the neutral pose for a standing robot; fall recovery
uses the separate stand_up_front / stand_up_back groups (see the stand_up
skill). Running ``stand`` while the IMU reports a fall drives the servos
through a standing pose from lying down, exactly when the operator asked for
an emergency stop.
"""

import threading

from bruhos.body.tonypi import TonyPiBody
from bruhos.schemas import Imu


class FakeAgc:
    def __init__(self):
        self.calls = []
        self.ran = threading.Event()

    def stopAction(self):
        self.calls.append("stopAction")

    def runActionGroup(self, group, **kw):
        self.calls.append(("run", group))
        self.ran.set()


class FakeImu:
    def __init__(self, imu):
        self._imu = imu

    def read(self):
        if isinstance(self._imu, Exception):
            raise self._imu
        return self._imu


def make_body(imu):
    body = TonyPiBody.__new__(TonyPiBody)
    body.agc = FakeAgc()
    body.actions = {"stand": "stand"}
    body.action_path = None
    body._halted = threading.Event()
    body.imu = imu
    return body


def test_halt_does_not_run_stand_group_while_fallen():
    body = make_body(FakeImu(Imu(pitch_deg=80.0, fallen=True, fell_forward=True)))
    body.halt()
    assert not body.agc.ran.wait(0.3), f"stand group ran on a fallen robot: {body.agc.calls}"
    assert body.agc.calls == ["stopAction"]


def test_halt_still_runs_stand_group_when_upright():
    body = make_body(FakeImu(Imu()))
    body.halt()
    assert body.agc.ran.wait(2.0)
    assert body.agc.calls == ["stopAction", ("run", "stand")]


def test_halt_still_runs_stand_group_without_imu():
    body = make_body(None)
    body.halt()
    assert body.agc.ran.wait(2.0)
    assert body.agc.calls == ["stopAction", ("run", "stand")]


def test_halt_does_not_raise_or_stand_when_imu_read_fails():
    body = make_body(FakeImu(OSError("i2c glitch")))
    body.halt()  # emergency stop must not raise on a sensor glitch
    assert not body.agc.ran.wait(0.3)
    assert body.agc.calls == ["stopAction"]
