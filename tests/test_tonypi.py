import threading

import pytest

from bruhos.body.tonypi import TonyPiBody

ACTION_PATH = "/home/pi/TonyPi/ActionGroups"


def make_body(agc):
    body = TonyPiBody.__new__(TonyPiBody)  # no SDK/camera/IMU on a dev machine
    body.agc = agc
    body.actions = {"forward": "go", "stand": "stand"}
    body.action_path = ACTION_PATH
    body._lock = threading.Lock()
    body._halted = threading.Event()
    body.holding = None
    return body


def test_internal_typeerror_does_not_rerun_action_group():
    calls = []

    class Agc:
        def runActionGroup(self, group, path=None):
            calls.append((group, path))
            raise TypeError("SDK bug after motion started")

    with pytest.raises(TypeError, match="SDK bug"):
        make_body(Agc()).act("forward")
    assert calls == [("go", ACTION_PATH)]  # exactly once, error not masked as success


def test_sdk_without_path_parameter_is_called_without_it():
    calls = []

    class Agc:
        def runActionGroup(self, group):
            calls.append(group)

    assert make_body(Agc()).act("forward") is True
    assert calls == ["go"]


def test_halt_stand_uses_action_path():
    calls, done = [], threading.Event()

    class Agc:
        def runActionGroup(self, group, path=None):
            calls.append((group, path))
            done.set()

        def stopAction(self):
            pass

    make_body(Agc()).halt()
    assert done.wait(2)
    assert calls == [("stand", ACTION_PATH)]
