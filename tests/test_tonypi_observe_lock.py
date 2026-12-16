"""TonyPi observe() must serialize shared sensor reads.

The camera, color/line detectors, IMU and frame counter are per-body shared
state. Before this fix, concurrent observe() calls could enter cap.read() at
the same time and interleave detector/IMU reads. Stdlib only: a fake
ActionGroupControl module stands in for the Hiwonder SDK, and camera/IMU are
disabled during construction before fakes are attached.
"""

import sys
import threading
import time
import types

from bruhos.body.tonypi import TonyPiBody
from bruhos.schemas import Imu, LineReading


class _FakeCap:
    def __init__(self):
        self.active = 0
        self.peak = 0
        self._guard = threading.Lock()

    def read(self):
        with self._guard:
            self.active += 1
            self.peak = max(self.peak, self.active)
        time.sleep(0.05)
        with self._guard:
            self.active -= 1
        return True, object()


class _FakeDetector:
    def detect(self, frame):
        return []


class _FakeLine:
    def read(self, frame):
        return LineReading()


class _FakeImu:
    def read(self):
        return Imu()


def test_concurrent_observe_serializes_camera_reads(monkeypatch):
    fake_sdk = types.ModuleType("ActionGroupControl")
    fake_sdk.runActionGroup = lambda group, **kw: None
    monkeypatch.setitem(sys.modules, "ActionGroupControl", fake_sdk)

    body = TonyPiBody({"body": {}, "camera": {"enabled": False}, "imu": {"enabled": False}, "actions": {}})
    cap = _FakeCap()
    body.cap = cap
    body.detector = _FakeDetector()
    body.line = _FakeLine()
    body.imu = _FakeImu()

    barrier = threading.Barrier(4)
    observations = []

    def worker():
        barrier.wait()
        observations.append(body.observe())

    threads = [threading.Thread(target=worker) for _ in range(4)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert cap.peak == 1
    assert sorted(obs.frame for obs in observations) == [1, 2, 3, 4]
