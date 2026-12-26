"""A closed TonyPi body must not drive the servos again (ElizaBridgeBody already refuses)."""

import threading

from bruhos.body.tonypi import TonyPiBody


def _body(calls):
    class AGC:
        def runActionGroup(self, group, **kw):
            calls.append(group)

        def stopAction(self):
            calls.append("stopAction")

    class Sensor:
        def __init__(self):
            self.releases = 0

        def release(self):
            self.releases += 1

        def close(self):
            self.releases += 1

    body = object.__new__(TonyPiBody)  # no hardware: wire only what act()/halt()/close() touch
    body.agc = AGC()
    body.actions = {"forward": "go_forward", "stand": "stand", "grab": "move_up"}
    body.action_path = None
    body._lock = threading.Lock()
    body._halted = threading.Event()
    body._closed = threading.Event()
    body.cap = Sensor()
    body.imu = Sensor()
    body.holding = None
    return body


def test_closed_tonypi_cannot_move_again():
    calls = []
    body = _body(calls)
    assert body.act("forward") is True
    body.close()
    assert body.act("forward") is False
    assert body.act("grab") is False
    assert calls == ["go_forward"]
    assert body.holding is None


def test_halt_after_close_does_not_stand_and_close_is_idempotent():
    calls = []
    body = _body(calls)
    body.close()
    body.halt()
    body.close()
    assert calls == []
    assert body.cap.releases == 1
    assert body.imu.releases == 1
