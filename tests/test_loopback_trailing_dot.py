"""`localhost.` is this machine: the trailing root dot does not make it foreign."""

import pytest

from bruhos._net import is_loopback, require_secure


@pytest.mark.parametrize("host", ["localhost.", "LOCALHOST.", "127.0.0.1."])
def test_trailing_dot_loopback(host):
    assert is_loopback(host)


@pytest.mark.parametrize("host", ["localhost..", "localhost.evil.example", "evil-localhost."])
def test_trailing_dot_lookalikes_are_not_loopback(host):
    assert not is_loopback(host)


def test_credential_may_go_to_localhost_with_trailing_dot():
    require_secure("http://localhost.:8080/v1", "the API key")
