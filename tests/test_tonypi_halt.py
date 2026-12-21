"""halt() must win over motion already queued on the action lock, and stand once."""

import threading

from bruhos.body.tonypi import TonyPiBody


class FakeAgc:
    def __init__(self):
        self.calls = []
        self.started = threading.Event()
        self.release = threading.Event()
        self.stand_done = threading.Event()
        self._lock = threading.Lock()

    def runActionGroup(self, group, **kw):
        with self._lock:
            self.calls.append(group)
            first_forward = group == "forward_group" and self.calls.count(group) == 1
        if first_forward:
            self.started.set()
            assert self.release.wait(5)
        if group == "stand_group":
            self.stand_done.set()

    def stopAction(self):
        pass


def make_body():
    body = TonyPiBody.__new__(TonyPiBody)
    body.actions = {"forward": "forward_group", "stand": "stand_group"}
    body.agc = FakeAgc()
    body.action_path = None
    body._lock = threading.Lock()
    body._halted = threading.Event()
    body.holding = None
    return body


def test_halt_blocks_queued_motion_and_stands_after_current_action():
    body = make_body()
    results = {}
    t1 = threading.Thread(target=lambda: results.__setitem__("first", body.act("forward")))
    t1.start()
    assert body.agc.started.wait(5)
    t2 = threading.Thread(target=lambda: results.__setitem__("queued", body.act("forward")))
    t2.start()
    threading.Event().wait(0.2)  # let the queued act pass its pre-lock halt check
    body.halt()
    body.agc.release.set()
    t1.join(5)
    t2.join(5)
    assert body.agc.stand_done.wait(5)
    assert results == {"first": True, "queued": False}
    assert body.agc.calls == ["forward_group", "stand_group"]


def test_repeated_halt_stands_only_once():
    body = make_body()
    body.halt()
    body.halt()
    assert body.agc.stand_done.wait(5)
    threading.Event().wait(0.2)
    assert body.agc.calls == ["stand_group"]
