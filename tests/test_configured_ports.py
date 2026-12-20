"""Port configuration is checked before a server or client touches the network."""

from unittest.mock import patch

import pytest

from bruhos import dashboard
from bruhos.body.eliza_bridge import ElizaBridgeBody


@pytest.mark.parametrize("port", [0, -1, 65536, True, "8765", 8765.0])
def test_dashboard_rejects_invalid_port_before_binding(port):
    with patch.object(dashboard, "ThreadingHTTPServer") as server:
        with pytest.raises(ValueError, match="dashboard port"):
            dashboard.serve(port=port)
        server.assert_not_called()


@pytest.mark.parametrize("port", [1, 65535])
def test_dashboard_accepts_port_boundaries(port):
    with patch.object(dashboard, "ThreadingHTTPServer") as server:
        dashboard.serve(port=port)
        assert server.call_args.args[0] == ("127.0.0.1", port)


@pytest.mark.parametrize("port", ["0", "-1", "65536", "abc", ""])
def test_invalid_bridge_port_does_not_connect_or_echo_url(port):
    url = f"wss://[::1]:{port}/bridge?token=example-only"
    with patch.object(ElizaBridgeBody, "_connect", side_effect=AssertionError("unexpected connection")):
        with pytest.raises(ValueError, match="bridge URL port") as exc:
            ElizaBridgeBody({"body": {"url": url}})
        assert "example-only" not in str(exc.value)


@pytest.mark.parametrize("url", ["ws://localhost", "wss://[::1]/bridge", "ws://[::1]:1", "wss://host:65535"])
def test_bridge_keeps_valid_and_omitted_ports(url):
    with patch.object(ElizaBridgeBody, "_connect"), patch.object(ElizaBridgeBody, "_action_durations"):
        assert ElizaBridgeBody({"body": {"url": url}}).url == url
