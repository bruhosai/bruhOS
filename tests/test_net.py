import pytest

from bruhos._net import is_loopback, require_secure


@pytest.mark.parametrize("host", ["localhost", "localhost.", "LOCALHOST.", "127.0.0.1", "[::1]", "::ffff:127.0.0.1"])
def test_loopback_spellings(host):
    assert is_loopback(host)


@pytest.mark.parametrize("host", ["example.com", "localhost.example.com", "192.168.1.1", "::ffff:192.168.1.1", "", None])
def test_non_loopback_hosts(host):
    assert not is_loopback(host)


def test_api_key_may_go_to_localhost_with_a_trailing_dot():
    require_secure("http://localhost.:8080/v1", "the API key")
    require_secure("http://[::ffff:127.0.0.1]:8080/v1", "the API key")
