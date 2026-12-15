"""Malformed bridge IMU telemetry must fail safe, never crash observe() or disable fall detection.

The bridge is a separate process speaking JSON: nothing stops it (or a backend
behind it) from sending imu_roll as a string, null, or the JSON literal NaN.
Before this fix observe() fed those values straight to float():

- "abc" / null raised ValueError / TypeError out of observe(), crashing the
  whole episode with a traceback instead of failing safe;
- NaN made every ``abs(roll) > fall_deg`` comparison False, so a fallen robot
  was reported upright and skills kept walking, and the NaN was written into
  the trace as invalid JSON;
- a non-object WebSocket frame (or unparseable JSON) killed the reader thread,
  so every later, valid telemetry frame was silently dropped.

A tilt axis that was reported but cannot be read is not evidence the robot is
upright, so observe() now reports fallen with fell_forward=None. A missing axis
keeps the historical upright default: a bridge with no IMU never reports one.
"""

import json
import math
import threading

import pytest

from bruhos.body.eliza_bridge import ElizaBridgeBody


def _body_with_telemetry(telemetry):
    body = object.__new__(ElizaBridgeBody)
    body.frame = 0
    body._entities = []
    body.holding = None
    body.fall_deg = 55.0
    body.forward_sign = 1
    body._telemetry = telemetry
    return body


@pytest.mark.parametrize("bad", ["abc", None, True, [0.1], {"deg": 3}, float("nan"),
                                 float("inf"), float("-inf"), 1e308])
def test_unreadable_imu_axis_fails_safe_as_fallen(bad):
    obs = _body_with_telemetry({"imu_roll": bad, "imu_pitch": 0.0}).observe()
    assert obs.imu.fallen
    assert obs.imu.fell_forward is None
    assert math.isfinite(obs.imu.roll_deg) and math.isfinite(obs.imu.pitch_deg)
    json.dumps(obs.to_dict(), allow_nan=False)  # the trace must stay strict JSON


def test_nan_pitch_does_not_disable_fall_detection():
    obs = _body_with_telemetry({"imu_roll": 0.0, "imu_pitch": float("nan")}).observe()
    assert obs.imu.fallen
    assert obs.imu.fell_forward is None


def test_missing_imu_axis_still_defaults_upright():
    obs = _body_with_telemetry({}).observe()
    assert not obs.imu.fallen
    assert obs.imu.roll_deg == 0.0 and obs.imu.pitch_deg == 0.0


def test_valid_imu_telemetry_unchanged():
    obs = _body_with_telemetry({"imu_roll": 0.0, "imu_pitch": 1.2}).observe()
    assert obs.imu.fallen and obs.imu.fell_forward
    obs = _body_with_telemetry({"imu_roll": 0.1, "imu_pitch": -0.1}).observe()
    assert not obs.imu.fallen and obs.imu.fell_forward is None


def test_numeric_string_imu_axis_is_read_as_degrees():
    # JSON bridges that serialise numbers as strings: float() reads them, and the
    # _imu_axis_degrees docstring says so. Pin it so the contract cannot drift.
    obs = _body_with_telemetry({"imu_roll": "0.1", "imu_pitch": "-0.1"}).observe()
    assert not obs.imu.fallen
    assert obs.imu.roll_deg == 5.7 and obs.imu.pitch_deg == -5.7


def test_reader_survives_malformed_frames():
    body = object.__new__(ElizaBridgeBody)
    body._pending = {}
    body._telemetry = {}
    body._entities = []
    body.hello = {}
    body._deadman = threading.Event()
    body._closed = threading.Event()
    body.ws = [
        "not json at all",
        json.dumps([1, 2, 3]),
        json.dumps({"event": "telemetry.basic", "data": [1, 2]}),
        json.dumps({"event": "telemetry.perception", "data": {"entities": 5}}),
        json.dumps({"event": "telemetry.perception", "data": {"entities": [5]}}),
        json.dumps({"event": "telemetry.perception",
                    "data": {"entities": [5, {"label": "cup", "x": 1.0, "y": 0.0}, "junk"]}}),
        json.dumps({"event": "telemetry.basic", "data": {"imu_roll": 0.5, "imu_pitch": 0.0}}),
    ]
    body._read()
    assert body._telemetry == {"imu_roll": 0.5, "imu_pitch": 0.0}
    # Non-object entries are dropped at store time; the valid entity survives and
    # observe() (which maps entries through to_detection) cannot crash on them.
    assert body._entities == [{"label": "cup", "x": 1.0, "y": 0.0}]
    body.frame = 0
    body.fall_deg = 45.0
    body.forward_sign = 1.0
    body.holding = None
    obs = body.observe()
    assert [o.label for o in obs.objects] == ["cup"]
