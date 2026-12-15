"""TonyPi halt: the stand action group must not run inside the SDK at the
same time as the action group act() is still unwinding."""

import threading

from bruhos.body import tonypi
from bruhos.body.tonypi import TonyPiBody


class FakeAGC:
    """Records how many runActionGroup calls are inside the SDK at once.

    stopAction only asks the running group to stop; like the real SDK it
    returns while that call is still unwinding.
    """

    def __init__(self):
        self.entered = threading.Event()
        self.release = threading.Event()
        self.groups = []
        self.active = 0
        self.max_active = 0
        self._mu = threading.Lock()

    def runActionGroup(self, group, **kw):
        with self._mu:
            self.groups.append(group)
            self.active += 1
            self.max_active = max(self.max_active, self.active)
        self.entered.set()
        self.release.wait(timeout=5)
        with self._mu:
            self.active -= 1

    def stopAction(self):
        pass


def make_body(monkeypatch, agc):
    monkeypatch.setattr(tonypi, "_load_agc", lambda sdk_path: agc)
    return TonyPiBody({
        "body": {},
        "actions": {"forward": "forward.d6a", "stand": "stand.d6a"},
        "camera": {"enabled": False},
        "imu": {"enabled": False},
    })


def test_halt_stand_group_waits_for_the_in_flight_action_group(monkeypatch):
    agc = FakeAGC()
    body = make_body(monkeypatch, agc)
    acting = threading.Thread(target=body.act, args=("forward",))
    acting.start()
    assert agc.entered.wait(timeout=5)  # forward is inside the SDK, holding the lock
    body.halt()                          # starts the stand group on its own thread
    # Give a stand thread that ignores the lock its chance to enter the SDK
    # while forward is still unwinding; a locked one stays out.
    threading.Event().wait(0.3)
    agc.release.set()
    acting.join(timeout=5)
    # The stand group runs on halt()'s own thread; wait for it to finish
    # entering the SDK before asserting on the recorded groups.
    deadline = threading.Event()
    for _ in range(100):
        with agc._mu:
            done = agc.groups == ["forward.d6a", "stand.d6a"] and agc.active == 0
        if done:
            break
        deadline.wait(0.05)
    assert agc.max_active == 1
    assert agc.groups == ["forward.d6a", "stand.d6a"]
