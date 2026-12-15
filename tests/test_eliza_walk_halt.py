"""A halt/deadman/disconnect during the final heartbeat must fail the walk."""

import threading
import time

import pytest

from bruhos.body.eliza_bridge import ElizaBridgeBody


def _body(calls, trip=None):
    body = ElizaBridgeBody.__new__(ElizaBridgeBody)
    body.walk = {
        "forward_x": 0.5,
        "turn_yaw": 0.5,
        "speed": 1.0,
        "height": 0.0,
        "forward_s": 0.01,
        "turn_s": 0.01,
        "heartbeat_s": 0.001,
    }
    body._halted = threading.Event()
    body._deadman = threading.Event()
    body._closed = threading.Event()
    body._lock = threading.Lock()
    sets = []

    def send(name, args=None, preempt=False):
        calls.append(name)
        if name == "walk.set":
            sets.append(name)
            if trip is not None and len(sets) == 2:
                getattr(body, trip).set()
                time.sleep(0.02)  # let the walk duration run out
        return {"ok": True}

    body._send = send
    return body


@pytest.mark.parametrize("trip", ["_halted", "_deadman", "_closed"])
def test_stop_during_final_heartbeat_fails_the_walk(trip):
    calls = []
    body = _body(calls, trip=trip)
    assert body.act("forward") is False
    assert calls[-1] == "walk.command"


def test_walk_without_a_stop_still_succeeds():
    calls = []
    body = _body(calls)
    assert body.act("forward") is True
    assert calls[-1] == "walk.command"
