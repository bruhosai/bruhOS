"""Single-number IPv4 loopback forms must read as loopback, not foreign hosts.

The system resolver maps the inet_aton single-number spellings of an IPv4
address -- decimal ``2130706433``, hex ``0x7f000001`` and octal
``017700000001`` all name 127.0.0.1 -- but ``ipaddress`` only parses the
dotted-quad spelling, so ``is_loopback`` reported those hosts as foreign.
That made ``require_secure`` refuse a credential to a plain-http endpoint on
this machine (and the dashboard answer 421 to such a Host) even though the
connection never leaves the loopback interface.
"""

import pytest

from bruhos._net import is_loopback, require_secure


@pytest.mark.parametrize("host", [
    "2130706433",      # 127.0.0.1 in decimal
    "2130706434",      # 127.0.0.2, still in 127.0.0.0/8
    "0x7f000001",      # 127.0.0.1 in hex
    "0X7F000001",      # host names are case-insensitive
    "017700000001",    # 127.0.0.1 in octal
])
def test_single_number_loopback_forms_are_loopback(host):
    assert is_loopback(host)


@pytest.mark.parametrize("host", [
    "134744072",       # 8.8.8.8 in decimal
    "0x08080808",      # 8.8.8.8 in hex
    "127",             # a single number is the whole address: 0.0.0.127
    "4294967296",      # one past the largest IPv4 value
    "0x7f000001junk",
    "2_130_706_433",   # underscores are Python literal syntax, not a host
    "-2130706433",
])
def test_single_number_non_loopback_forms_stay_foreign(host):
    assert not is_loopback(host)


def test_require_secure_allows_numeric_loopback_http():
    require_secure("http://2130706433:8000/v1", "the API key")
    require_secure("ws://0x7f000001:9100", "the bridge token")


def test_require_secure_still_refuses_numeric_foreign_http():
    with pytest.raises(ValueError, match="cleartext"):
        require_secure("http://134744072:8000/v1", "the API key")
