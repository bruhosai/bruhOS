"""TonyPi halt() must still attempt the stand recovery when stopping fails."""

import threading

from bruhos.body.tonypi import TonyPiBody


class FailingStopAGC:
    """Hiwonder SDK stub whose stop call fails, e.g. a busy servo bus."""

    def __init__(self):
        self.calls = []
        self.stand_done = threading.Event()

    def stopAction(self):
        raise RuntimeError("servo bus busy")

    def runActionGroup(self, group, path=None):
        self.calls.append(group)
        self.stand_done.set()


def make_body(agc):
    body = TonyPiBody.__new__(TonyPiBody)
    body.agc = agc
    body.actions = {"stand": "stand_group"}
    body.action_path = None
    body._lock = threading.Lock()
    body._halted = threading.Event()
    body.holding = None
    return body


def test_halt_stands_even_when_stop_action_raises():
    agc = FailingStopAGC()
    body = make_body(agc)

    body.halt()  # must not raise: halt is the safety path

    assert agc.stand_done.wait(2.0), "stand group never ran after stopAction raised"
    assert agc.calls == ["stand_group"]
    assert body._halted.is_set()
    assert body.act("stand") is False
