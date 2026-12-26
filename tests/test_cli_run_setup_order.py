"""A bad brain config must not leave a constructed body unclosed.

``cmd_run`` used to construct the body first (TonyPi opens the camera/IMU,
the eliza bridge opens a websocket plus reader thread) and only then build
the brain, outside the try/finally that closes the body. An unknown brain
name or bad [brain] config therefore leaked the opened hardware/connection.
"""

import argparse

import pytest

from bruhos import cli


class _FakeBody:
    name = "fake"

    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True


def test_bad_brain_config_does_not_leak_constructed_body(monkeypatch):
    bodies = []

    def fake_body(name, cfg, fall_prob, seed):
        body = _FakeBody()
        bodies.append(body)
        return body

    monkeypatch.setattr(cli, "_body", fake_body)
    args = argparse.Namespace(
        config=None, body="tonypi", brain="no-such-brain",
        traces=None, fall_prob=0.0, seed=0, instruction="Wave hello.",
    )
    with pytest.raises(ValueError, match="unknown brain"):
        cli.cmd_run(args)
    # Either the body is never constructed, or it is closed on the way out.
    assert all(body.closed for body in bodies)
