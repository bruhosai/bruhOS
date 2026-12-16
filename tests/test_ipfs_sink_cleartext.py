import pytest

from bruhos.trace.sinks import IpfsSink


def test_ipfs_sink_refuses_cleartext_remote_api():
    with pytest.raises(ValueError, match="cleartext"):
        IpfsSink(api="http://192.0.2.10:5001")


def test_ipfs_sink_accepts_loopback_and_https():
    assert IpfsSink().api == "http://127.0.0.1:5001"
    assert IpfsSink(api="https://ipfs.example.com:5001").api == "https://ipfs.example.com:5001"


def test_ipfs_sink_allow_insecure_opt_in():
    sink = IpfsSink(api="http://192.0.2.10:5001", allow_insecure=True)
    assert sink.api == "http://192.0.2.10:5001"
