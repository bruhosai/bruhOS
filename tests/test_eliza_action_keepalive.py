"""An action group longer than the bridge deadman must be kept alive until it finishes.

The elizaOS bridge stops the robot when no motion command arrives for ``deadman_timeout_s`` (1 s on
the hiwonder-ainex profile) and counts ``action.play`` as a single command. ``wave`` on that profile
lasts 2 s, so without a heartbeat it is cut off half way and can never succeed.
"""

import json
import threading
import time

import pytest

pytest.importorskip("websockets")
from websockets.exceptions import ConnectionClosed  # noqa: E402
from websockets.sync.server import serve  # noqa: E402

from bruhos.body.eliza_bridge import ElizaBridgeBody  # noqa: E402
from bruhos.brain import make_planner  # noqa: E402
from bruhos.runtime import Runtime  # noqa: E402

DEADMAN_S = 0.4
WAVE_S = 1.0


class DeadmanBridge:
    """Follows ``_deadman_pump``: a motion command takes ownership and refreshes it, a stop drops it."""

    def __init__(self, refuse_walk_set=False):
        self.commands: list[tuple[str, dict]] = []
        self.trips = 0
        self.refuse_walk_set = refuse_walk_set
        self.server = serve(self._handle, "127.0.0.1", 0)
        self.url = f"ws://127.0.0.1:{self.server.socket.getsockname()[1]}"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def _handle(self, ws):
        last = None                      # time of the last motion command while the session owns motion
        try:
            while True:
                try:
                    msg = json.loads(ws.recv(timeout=0.02))
                except TimeoutError:
                    msg = None
                if msg:
                    command, payload = msg["command"], msg["payload"]
                    self.commands.append((command, payload))
                    ok = not (command == "walk.set" and self.refuse_walk_set)
                    if command in {"action.play", "walk.set", "walk.command"}:
                        last = None if payload.get("action") == "stop" else time.monotonic()
                    data = {"profile": {"actions": {"groups": {"wave": {"duration_s": WAVE_S}}}}}
                    ws.send(json.dumps({"type": "response", "request_id": msg["request_id"], "ok": ok,
                                        "data": data if command == "profile.describe" else {}}))
                if last is not None and time.monotonic() - last >= DEADMAN_S:
                    last = None
                    self.trips += 1
                    ws.send(json.dumps({"type": "event", "event": "safety.deadman_triggered", "data": {}}))
        except ConnectionClosed:
            pass


@pytest.fixture
def make_body():
    opened = []

    def make(**kw):
        bridge = DeadmanBridge(**kw)
        body = ElizaBridgeBody({"body": {"url": bridge.url}, "walk": {"heartbeat_s": 0.1},
                                "actions": {"wave": "wave"}})
        opened.append((bridge, body))
        return bridge, body

    yield make
    for bridge, body in opened:
        body.close()
        bridge.server.shutdown()


def test_action_longer_than_the_deadman_runs_to_completion(make_body):
    bridge, body = make_body()
    start = time.monotonic()
    assert body.act("wave")
    assert time.monotonic() - start >= WAVE_S
    assert bridge.trips == 0


def test_wave_instruction_succeeds_on_a_bridge_with_a_deadman(make_body):
    _, body = make_body()
    ep = Runtime(body, make_planner("rules")).run("Wave hello.")
    assert ep.success, ep.end_reason


def test_keepalive_never_walks_and_never_replays_the_action(make_body):
    bridge, body = make_body()
    body.act("wave")
    names = [c for c, _ in bridge.commands]
    beats = [p for c, p in bridge.commands if c == "walk.set"]
    assert beats and all((p["x"], p["y"], p["yaw"]) == (0.0, 0.0, 0.0) for p in beats)
    assert names.count("action.play") == 1
    assert "walk.command" not in names


def test_refused_keepalive_fails_the_action(make_body):
    _, body = make_body(refuse_walk_set=True)
    start = time.monotonic()
    assert not body.act("wave")
    assert time.monotonic() - start < DEADMAN_S          # at the refusal, not when the deadman trips
