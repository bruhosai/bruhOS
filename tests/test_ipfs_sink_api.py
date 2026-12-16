import pytest

from bruhos.trace.sinks import IpfsSink


@pytest.mark.parametrize("api", [
    "ftp://127.0.0.1:5001",
    "file:///tmp/kubo",
    "//127.0.0.1:5001",
    "http:///api",
    "http://127.0.0.1:5001?token=secret",
    "http://127.0.0.1:5001#frag",
    " http://127.0.0.1:5001",
    "http://127.0.0.1:99999",
    "http://[::1",
    "",
])
def test_ipfs_api_base_the_add_endpoint_cannot_be_built_from_is_rejected(api):
    with pytest.raises(ValueError, match="IpfsSink api"):
        IpfsSink(api)


@pytest.mark.parametrize("api,expected", [
    ("http://127.0.0.1:5001", "http://127.0.0.1:5001"),
    ("https://kubo.example/kubo/", "https://kubo.example/kubo"),
])
def test_usable_ipfs_api_bases_still_construct(api, expected):
    assert IpfsSink(api).api == expected
