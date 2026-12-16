"""Observation.t must mean the same thing on every body: seconds since the body
started. The sim reports simulated elapsed time from 0, but the TonyPi and
eliza-bridge bodies reported raw time.monotonic() (seconds since an arbitrary
origin such as boot), so trace step times and the observation JSON sent to the
brain were incomparable across bodies and with the episode's own timestamps.
"""

import time

from bruhos.body.eliza_bridge import ElizaBridgeBody
from bruhos.body.tonypi import TonyPiBody
from bruhos.sim.kinematic import SimBody

NOW = 100_000.0          # a plausible monotonic() reading on a long-uptime Pi
STARTED = NOW - 10.0     # body constructed 10 s ago


def test_sim_observation_time_starts_at_zero():
    assert SimBody().observe().t == 0.0


def test_tonypi_observation_time_is_seconds_since_body_start(monkeypatch):
    monkeypatch.setattr(time, "monotonic", lambda: NOW)
    body = TonyPiBody.__new__(TonyPiBody)   # no SDK/camera/IMU needed for observe()
    body.frame, body.cap, body.imu, body.holding, body._t0 = 0, None, None, None, STARTED
    assert body.observe().t == 10.0


def test_eliza_observation_time_is_seconds_since_body_start(monkeypatch):
    monkeypatch.setattr(time, "monotonic", lambda: NOW)
    body = ElizaBridgeBody.__new__(ElizaBridgeBody)   # no bridge connection needed
    body.frame, body._telemetry, body._entities = 0, {}, []
    body.fall_deg, body.forward_sign, body.holding, body._t0 = 55.0, 1, None, STARTED
    assert body.observe().t == 10.0
