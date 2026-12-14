import pytest

from bruhos.body.eliza_bridge import ElizaBridgeBody


class _FakeSocket:
    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True


def test_failed_construction_after_connect_closes_the_socket(monkeypatch):
    sock = _FakeSocket()
    monkeypatch.setattr(ElizaBridgeBody, "_connect", lambda self: setattr(self, "ws", sock))

    def _boom(self):
        raise RuntimeError("profile.describe exploded")

    monkeypatch.setattr(ElizaBridgeBody, "_action_durations", _boom)
    with pytest.raises(RuntimeError, match="profile.describe exploded"):
        ElizaBridgeBody({})
    assert sock.closed
