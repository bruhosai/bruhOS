"""Regression tests for ElizaBridgeBody._send() serialization and closed-bridge wakeup race."""

from __future__ import annotations

import json
import threading
import time

import pytest

from bruhos.body.eliza_bridge import BridgeError, ElizaBridgeBody


class _ConcurrentFakeWS:
    """Fake websocket that detects concurrent send() calls and replies cleanly."""

    def __init__(self, send_delay_s: float = 0.05):
        self.send_delay_s = send_delay_s
        self._in_send = False
        self.overlap_detected = False
        self.sent_commands: list[str] = []
        self._guard = threading.Lock()
        self.body: ElizaBridgeBody | None = None

    def send(self, raw: str) -> None:
        with self._guard:
            if self._in_send:
                self.overlap_detected = True
            self._in_send = True
        try:
            time.sleep(self.send_delay_s)
            msg = json.loads(raw)
            self.sent_commands.append(msg["command"])
            if self.body is not None:
                slot = self.body._pending.get(msg["request_id"])
                if slot:
                    slot[1].append({"type": "response", "request_id": msg["request_id"], "ok": True, "data": {}})
                    slot[0].set()
        finally:
            with self._guard:
                self._in_send = False

    def close(self) -> None:
        pass


class _SilentWS:
    """Fake websocket that accepts send() without responding (simulates lost-wakeup after _read exited)."""

    def send(self, raw: str) -> None:
        pass

    def close(self) -> None:
        pass


def test_send_after_reader_closed_fails_immediately_without_waiting_full_timeout():
    """If _read() has already set _closed, _send() must fail immediately instead of hanging for self.timeout."""
    body = ElizaBridgeBody.__new__(ElizaBridgeBody)
    body.timeout = 1.5
    body._halted = threading.Event()
    body._closed = threading.Event()
    body._lock = threading.Lock()
    body._send_lock = threading.Lock()
    body._pending = {}
    body.ws = _SilentWS()

    # Simulate _read() having already exited and set _closed.
    body._closed.set()

    t0 = time.monotonic()
    with pytest.raises(BridgeError):
        body._send("walk.command", {"action": "stop"}, preempt=True)
    elapsed = time.monotonic() - t0
    assert elapsed < 0.3, f"_send() hung for {elapsed:.2f}s after bridge was already closed"


def test_concurrent_send_calls_are_serialized():
    """Concurrent _send() calls (e.g. act() thread and halt() e-stop thread) must not overlap inside ws.send()."""
    ws = _ConcurrentFakeWS(send_delay_s=0.06)
    body = ElizaBridgeBody.__new__(ElizaBridgeBody)
    body.timeout = 2.0
    body._halted = threading.Event()
    body._closed = threading.Event()
    body._lock = threading.Lock()
    body._send_lock = threading.Lock()
    body._pending = {}
    body.ws = ws
    ws.body = body

    barrier = threading.Barrier(2)
    errors: list[Exception] = []

    def worker(cmd: str) -> None:
        try:
            barrier.wait(timeout=1.0)
            resp = body._send(cmd, {"action": "stop"}, preempt=(cmd == "walk.command"))
            assert resp.get("ok") is True
        except Exception as exc:
            errors.append(exc)

    t1 = threading.Thread(target=worker, args=("walk.set",))
    t2 = threading.Thread(target=worker, args=("walk.command",))
    t1.start()
    t2.start()
    t1.join(timeout=3.0)
    t2.join(timeout=3.0)

    assert not errors, f"unexpected worker errors: {errors}"
    assert not ws.overlap_detected, "concurrent ws.send() calls overlapped without send lock"
    assert sorted(ws.sent_commands) == ["walk.command", "walk.set"]
