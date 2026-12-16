import json
import threading

from bruhos.body.eliza_bridge import ElizaBridgeBody


def _body(frames):
    body = object.__new__(ElizaBridgeBody)
    body.ws = iter(frames)
    body._pending = {}
    body._telemetry = {}
    body._entities = []
    body.hello = {}
    body._deadman = threading.Event()
    body._closed = threading.Event()
    return body


def test_malformed_frames_do_not_kill_the_reader():
    body = _body([
        "not json",
        json.dumps(["ping"]),
        json.dumps({"event": "telemetry.basic", "data": []}),
        json.dumps({"event": "telemetry.basic", "data": {"imu_roll": 0.1}}),
        json.dumps({"event": "telemetry.perception",
                    "data": {"entities": [{"label": "red block", "x": 0.5, "y": 0.0}, "junk", 42]}}),
    ])
    body._read()
    assert body._telemetry == {"imu_roll": 0.1}
    assert body._entities == [{"label": "red block", "x": 0.5, "y": 0.0}]
