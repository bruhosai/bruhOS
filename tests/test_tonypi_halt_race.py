"""A primitive queued behind the TonyPi lock must not run after halt().

Failing-test-first for a reproduced defect: on base, ``act()`` checked the
halted flag only before acquiring the lock, so a second primitive that was
already waiting on the lock executed after ``halt()`` had stopped the robot
(calls were ``forward, STOP, stand, turn``). The stand group spawned by
``halt()`` also ran concurrently with the in-flight primitive instead of
serializing on the same lock. Halt is the e-stop path: nothing queued may
move the robot after it.
"""

import threading
import time

from bruhos.body.tonypi import TonyPiBody


class _FakeAGC:
    def __init__(self):
        self.calls = []
        self.entered = threading.Event()
        self.release = threading.Event()

    def runActionGroup(self, group, **kw):
        self.calls.append(group)
        if group == "forward_group":
            self.entered.set()
            self.release.wait(5)

    def stopAction(self):
        self.calls.append("STOP")


def _body():
    body = TonyPiBody.__new__(TonyPiBody)
    body.actions = {"forward": "forward_group", "turn_left": "turn_group",
                    "stand": "stand_group"}
    body.agc = _FakeAGC()
    body.action_path = None
    body._lock = threading.Lock()
    body._halted = threading.Event()
    body.holding = None
    return body


def test_queued_primitive_does_not_run_after_halt():
    body = _body()
    results = {}
    a = threading.Thread(target=lambda: results.__setitem__("a", body.act("forward")))
    a.start()
    assert body.agc.entered.wait(5)
    b = threading.Thread(target=lambda: results.__setitem__("b", body.act("turn_left")))
    b.start()
    time.sleep(0.2)  # B passed the halt check and is waiting on the lock
    body.halt()
    body.agc.release.set()
    a.join(5)
    b.join(5)
    deadline = time.time() + 5
    while "stand_group" not in body.agc.calls and time.time() < deadline:
        time.sleep(0.01)
    assert results["b"] is False
    assert "turn_group" not in body.agc.calls
    # Stand serializes after the in-flight primitive, never concurrent with it.
    assert body.agc.calls.index("stand_group") > body.agc.calls.index("forward_group")
