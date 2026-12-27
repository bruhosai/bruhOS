"""A primitive the bridge stopped for safety must not be reported as done.

The elizaOS bridge stops the robot itself when telemetry shows a fall, a low battery or a stale
sensor, and says so with ``safety.policy_guard`` (``safety.stop_retry`` while that stop is still
unacknowledged). It is not the deadman, so ``safety.deadman_triggered`` is never sent for it.
"""

import json
import threading
import time

import pytest

pytest.importorskip("websockets")
from websockets.sync.server import serve  # noqa: E402

from bruhos.body.eliza_bridge import ElizaBridgeBody  # noqa: E402
from bruhos.brain import make_planner  # noqa: E402
from bruhos.runtime import Runtime  # noqa: E402


class GuardBridge:
    """Accepts every command, then emits ``event`` shortly after motion starts."""

    def __init__(self, event):
        self.event = event
        self.server = serve(self._handle, "127.0.0.1", 0)
        self.url = f"ws://127.0.0.1:{self.server.socket.getsockname()[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def _handle(self, ws):
        for raw in ws:
            msg = json.loads(raw)
            data = {"profile": {"actions": {"groups": {"wave": {"duration_s": 0.4}}}}}
            ws.send(json.dumps({"type": "response", "request_id": msg["request_id"], "ok": True,
                                "data": data if msg["command"] == "profile.describe" else {}}))
            if msg["command"] == "action.play" or msg["payload"].get("action") == "start":
                time.sleep(0.05)
                ws.send(json.dumps({"type": "event", "event": self.event, "data": {
                    "reason": "battery 6500 mV at or below profile limit 6600 mV", "response_ok": True}}))


@pytest.fixture
def make_body():
    opened = []

    def make(event):
        bridge = GuardBridge(event)
        body = ElizaBridgeBody({"body": {"url": bridge.url}, "actions": {"wave": "wave"},
                                "walk": {"forward_s": 0.4, "heartbeat_s": 0.05}})
        opened.append((bridge, body))
        return body

    yield make
    for bridge, body in opened:
        body.close()
        bridge.server.shutdown()


@pytest.mark.parametrize("event", ["safety.policy_guard", "safety.stop_retry"])
@pytest.mark.parametrize("primitive", ["wave", "forward"])
def test_primitive_fails_when_the_bridge_stops_the_robot(make_body, event, primitive):
    assert not make_body(event).act(primitive)


def test_episode_is_not_successful_when_the_bridge_stops_the_robot(make_body):
    ep = Runtime(make_body("safety.policy_guard"), make_planner("rules")).run("Wave hello.")
    assert not ep.success


@pytest.mark.parametrize("primitive", ["wave", "forward"])
def test_other_events_do_not_fail_the_primitive(make_body, primitive):
    assert make_body("policy.status").act(primitive)
