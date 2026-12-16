import threading
import time

import bruhos.body.tonypi as tonypi


class FakeAGC:
    def __init__(self):
        self.calls = []

    def runActionGroup(self, group, **kw):
        self.calls.append(group)

    def stopAction(self):
        self.calls.append("<stop>")


def make_body(monkeypatch):
    fake = FakeAGC()
    monkeypatch.setattr(tonypi, "_load_agc", lambda path: fake)
    cfg = {
        "body": {},
        "actions": {"wave": "wave_group", "stand": "stand_group"},
        "camera": {"enabled": False},
        "imu": {"enabled": False},
    }
    return tonypi.TonyPiBody(cfg), fake


def test_queued_primitive_does_not_run_after_halt(monkeypatch):
    body, fake = make_body(monkeypatch)
    # Hold the action lock so act() passes its first halt check and then queues,
    # the same window a preemption (or a concurrent act()) opens on hardware.
    body._lock.acquire()
    result = {}
    t = threading.Thread(target=lambda: result.__setitem__("wave", body.act("wave")))
    t.start()
    time.sleep(0.2)  # let the queued call reach the lock
    body.halt()
    time.sleep(0.2)  # let the halt stand group run
    body._lock.release()
    t.join(timeout=5)
    assert not t.is_alive()
    assert result["wave"] is False
    assert "wave_group" not in fake.calls


def test_primitive_still_runs_when_not_halted(monkeypatch):
    body, fake = make_body(monkeypatch)
    assert body.act("wave") is True
    assert fake.calls == ["wave_group"]
