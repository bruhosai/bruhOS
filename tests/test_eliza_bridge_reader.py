"""Regression tests for ElizaBridgeBody._read resilience on malformed websocket frames (#7861)."""

import json
import queue
import threading
import time

from bruhos.body.eliza_bridge import ElizaBridgeBody


class _QueueWS:
    """In-memory websocket double feeding raw frames to _read() and echoing commands."""

    def __init__(self, responder=None):
        self.incoming: queue.Queue = queue.Queue()
        self.sent: list[dict] = []
        self.responder = responder
        self.closed = False

    def push(self, raw):
        self.incoming.put(raw)

    def send(self, payload: str):
        msg = json.loads(payload)
        self.sent.append(msg)
        if self.responder is not None:
            self.responder(self, msg)

    def close(self):
        self.closed = True
        self.incoming.put(StopIteration)

    def __iter__(self):
        while True:
            item = self.incoming.get()
            if item is StopIteration:
                return
            yield item


def _make_wired_body(responder=None) -> tuple[ElizaBridgeBody, _QueueWS]:
    ws = _QueueWS(responder=responder)
    body = object.__new__(ElizaBridgeBody)
    body.url = "ws://127.0.0.1:9100"
    body.timeout = 1.0
    body.fall_deg = 28.0
    body.forward_sign = 1.0
    body.allow_insecure = False
    body.walk = {"speed": 2, "height": 0.036, "forward_x": 0.02, "turn_yaw": 5.0,
                 "forward_s": 0.1, "turn_s": 0.1, "heartbeat_s": 0.05}
    body.actions = {"wave": "wave"}
    body.durations = {"wave": 0.01}
    body._lock = threading.Lock()
    body._pending = {}
    body._telemetry = {}
    body._entities = []
    body._halted = threading.Event()
    body._closed = threading.Event()
    body._deadman = threading.Event()
    body.frame = 0
    body.holding = None
    body.hello = {}
    body.ws = ws
    body._reader = threading.Thread(target=body._read, name="eliza-bridge-reader", daemon=True)
    body._reader.start()
    return body, ws


def test_malformed_bridge_frames_do_not_kill_reader_or_inflight_commands():
    gate = threading.Event()

    def responder(ws: _QueueWS, cmd: dict):
        def _deliver():
            gate.wait(1.0)
            ws.push(json.dumps({
                "type": "response",
                "request_id": cmd["request_id"],
                "ok": True,
                "data": {},
            }))
        threading.Thread(target=_deliver, daemon=True).start()

    body, ws = _make_wired_body(responder=responder)
    try:
        # Start an in-flight action.play while injecting malformed frames onto the stream
        res_holder = []
        t = threading.Thread(target=lambda: res_holder.append(body.act("wave")))
        t.start()
        deadline = time.monotonic() + 1.0
        while not ws.sent and time.monotonic() < deadline:
            time.sleep(0.005)

        for bad in (
            "not-json-at-all{{{",
            "[]",
            "42",
            "null",
            json.dumps({"type": "response", "request_id": ["unhashable"]}),
            json.dumps({"type": "response", "request_id": {"bad": 1}}),
            json.dumps({"type": "event", "event": "telemetry.basic", "data": "not-an-object"}),
            json.dumps({"type": "event", "event": "telemetry.basic", "data": ["array"]}),
            json.dumps({"type": "event", "event": "telemetry.basic", "data": {"imu_pitch": "nan_str"}}),
            json.dumps({"type": "event", "event": "telemetry.perception", "data": None}),
            json.dumps({"type": "event", "event": "telemetry.perception", "data": {"entities": None}}),
            json.dumps({"type": "event", "event": "telemetry.perception", "data": {"entities": ["not-a-dict", {"label": "red ball", "x": 1.0, "y": 1.0}]}}),
        ):
            ws.push(bad)

        # Follow with valid telemetry + release the in-flight response
        ws.push(json.dumps({"type": "event", "event": "telemetry.basic", "data": {"imu_roll": 0.0, "imu_pitch": 0.9}}))
        gate.set()
        t.join(2.0)

        assert res_holder == [True], f"expected act('wave') to succeed, got {res_holder}"
        assert not body._closed.is_set(), "reader thread must stay alive after malformed frames"
        obs = body.observe()
        assert obs.imu.fallen is True
        assert obs.find("red_ball") is not None
        assert body.act("wave") is True
    finally:
        body.close()
        body._reader.join(1.0)
