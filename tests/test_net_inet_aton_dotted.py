"""Dotted inet_aton spellings with hex/octal parts name the same address.

The system resolver maps 0x7f.0.0.1, 0177.0.0.1 and 0x7f.1 onto 127.0.0.1,
but ipaddress only parses the dotted-decimal spelling, so is_loopback
reported those hosts as foreign. That made require_secure refuse a credential
to a plain-http endpoint on this machine (and the dashboard answer 421 to
such a Host) even though the connection never leaves the loopback interface.
"""

import pytest

from bruhos._net import is_loopback, require_secure


@pytest.mark.parametrize("host", [
    "0x7f.0.0.1",        # 127.0.0.1, hex first part
    "0177.0.0.1",        # 127.0.0.1, octal first part
    "127.0.0.01",        # 127.0.0.1, octal last part
    "0x7f.1",            # last part spans the remaining three bytes
    "0177.1",
    "127.0x1",
    "0x7f.0.1",          # three parts: last spans two bytes
    "0X7F.0.0.1",        # host names are case-insensitive
])
def test_dotted_hex_octal_loopback_forms_are_loopback(host):
    assert is_loopback(host)


@pytest.mark.parametrize("host", [
    "0300.0250.0.1",     # 192.168.0.1 in octal: foreign, not loopback
    "0xc0.0xa8.0.1",     # 192.168.0.1 in hex
    "0x80.0.0.1",        # 128.0.0.1
    "0128.0.0.1",        # 8 is not an octal digit: not an inet_aton spelling
    "0x7f.0.0.256",      # last part overflows its byte
    "0x7f.16777216",     # last part overflows the remaining three bytes
    "0x100.0.0.1",       # a non-final part overflows its byte
    "0x7f_0.0.0.1",      # underscores are Python literal syntax, not a host
    "0x7f..1",
    "0x.0.0.1",
])
def test_dotted_hex_octal_non_loopback_forms_stay_foreign(host):
    assert not is_loopback(host)


def test_require_secure_allows_dotted_hex_octal_loopback_http():
    require_secure("http://0x7f.0.0.1:8000/v1", "the API key")
    require_secure("ws://0177.0.0.1:9100", "the bridge token")


def test_require_secure_still_refuses_dotted_hex_octal_foreign_http():
    with pytest.raises(ValueError, match="cleartext"):
        require_secure("http://0300.0250.0.1:8000/v1", "the API key")
