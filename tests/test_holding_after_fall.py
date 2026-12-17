"""A fall drops the carried load, so a fallen body must not keep reporting it held.

The sim body drops ``holding`` when it falls, and the rules planner / runtime
rely on ``Observation.holding`` to decide whether to deliver the load or fetch
it again. The TonyPi and eliza-bridge bodies only ever set their local
``holding`` guess on grab/release, so after a fall they kept reporting
``holding="object"`` while lying on the floor with the load dropped.
"""

import sys
import types

from bruhos.body.eliza_bridge import ElizaBridgeBody
from bruhos.body.tonypi import TonyPiBody
from bruhos.schemas import Imu


def _tonypi(monkeypatch, imu):
    agc = types.ModuleType("ActionGroupControl")
    agc.runActionGroup = lambda group, path=None: None
    monkeypatch.setitem(sys.modules, "ActionGroupControl", agc)
    cfg = {"body": {}, "actions": {}, "camera": {"enabled": False}, "imu": {"enabled": False}}
    body = TonyPiBody(cfg)
    body.imu = types.SimpleNamespace(read=lambda: imu)
    body.holding = "object"
    return body


def test_tonypi_observe_clears_holding_when_fallen(monkeypatch):
    body = _tonypi(monkeypatch, Imu(roll_deg=0.0, pitch_deg=80.0, fallen=True, fell_forward=True))
    obs = body.observe()
    assert obs.imu.fallen
    assert obs.holding is None


def test_tonypi_observe_keeps_holding_when_upright(monkeypatch):
    body = _tonypi(monkeypatch, Imu())
    assert body.observe().holding == "object"


def _bridge(imu_pitch):
    body = ElizaBridgeBody.__new__(ElizaBridgeBody)
    body.frame = 0
    body._telemetry = {"imu_roll": 0.0, "imu_pitch": imu_pitch}
    body._entities = []
    body.fall_deg = 28.0
    body.forward_sign = 1
    body.holding = "object"
    return body


def test_bridge_observe_clears_holding_when_fallen():
    obs = _bridge(imu_pitch=1.0).observe()
    assert obs.imu.fallen
    assert obs.holding is None


def test_bridge_observe_keeps_holding_when_upright():
    assert _bridge(imu_pitch=0.0).observe().holding == "object"
