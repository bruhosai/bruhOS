"""A dropped bridge session must fail the primitive, not report success or raise."""

import threading
import time

from bruhos.body.eliza_bridge import ElizaBridgeBody


def _bare_body():
    body = ElizaBridgeBody.__new__(ElizaBridgeBody)
    body._halted = threading.Event()
    body._closed = threading.Event()
    body._deadman = threading.Event()
    body._lock = threading.Lock()
    body._pending = {}
    body.timeout = 0.2
    body.actions = {"wave": "wave"}
    body.durations = {"wave": 5.0}
    body.holding = None
    return body


def test_disconnect_during_action_reports_failure_promptly():
    body = _bare_body()

    def send_then_drop(command, payload, preempt=False):
        body._closed.set()  # session drops right after the bridge accepts the action
        return {"ok": True}

    body._send = send_then_drop
    start = time.monotonic()
    assert not body.act("wave")
    assert time.monotonic() - start < 1.0  # does not wait out the 5 s action duration


def test_send_on_dead_session_returns_false_instead_of_raising():
    body = _bare_body()

    class DeadWS:
        def send(self, raw):
            raise ConnectionResetError("closed")

    body.ws = DeadWS()
    assert not body.act("wave")
    body.halt()  # must stay safe to call on a dead session
