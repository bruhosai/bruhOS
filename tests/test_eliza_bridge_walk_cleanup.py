import threading

import pytest

from bruhos.body.eliza_bridge import BridgeError, ElizaBridgeBody


def _stub_bridge_body(send_fn) -> ElizaBridgeBody:
    body = ElizaBridgeBody.__new__(ElizaBridgeBody)
    body.walk = {
        "speed": 2,
        "height": 0.036,
        "forward_x": 0.02,
        "turn_yaw": 4.0,
        "forward_s": 0.05,
        "turn_s": 0.05,
        "heartbeat_s": 0.01,
    }
    body._lock = threading.Lock()
    body._halted = threading.Event()
    body._closed = threading.Event()
    body._deadman = threading.Event()
    body.holding = None
    body._send = send_fn
    return body


def test_walk_start_timeout_still_sends_preemptive_stop():
    sent: list[tuple[str, dict, bool]] = []

    def fake_send(command: str, payload: dict, preempt: bool = False) -> dict:
        sent.append((command, dict(payload), preempt))
        if command == "walk.command" and payload.get("action") == "start":
            raise BridgeError("no response")
        return {"ok": True}

    body = _stub_bridge_body(fake_send)
    assert body.act("forward") is False
    assert [(c, p.get("action"), pr) for c, p, pr in sent] == [
        ("walk.set", None, False),
        ("walk.command", "start", False),
        ("walk.command", "stop", True),
    ]


def test_walk_start_timeout_preserves_original_error_when_stop_also_fails():
    sent: list[tuple[str, dict, bool]] = []

    def fake_send(command: str, payload: dict, preempt: bool = False) -> dict:
        sent.append((command, dict(payload), preempt))
        if command == "walk.command" and payload.get("action") == "start":
            raise BridgeError("start timeout")
        if command == "walk.command" and payload.get("action") == "stop":
            raise BridgeError("stop timeout")
        return {"ok": True}

    body = _stub_bridge_body(fake_send)
    with pytest.raises(BridgeError, match="start timeout"):
        body._walk("forward")
    assert sent[-1] == ("walk.command", {"action": "stop"}, True)


def test_walk_start_explicit_refusal_does_not_send_stop():
    sent: list[tuple[str, dict, bool]] = []

    def fake_send(command: str, payload: dict, preempt: bool = False) -> dict:
        sent.append((command, dict(payload), preempt))
        if command == "walk.command" and payload.get("action") == "start":
            return {"ok": False}
        return {"ok": True}

    body = _stub_bridge_body(fake_send)
    assert body.act("forward") is False
    assert [(c, p.get("action")) for c, p, _ in sent] == [
        ("walk.set", None),
        ("walk.command", "start"),
    ]
