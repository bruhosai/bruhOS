"""Small network helpers shared by brains and bodies."""

from __future__ import annotations

import ipaddress
import re
from urllib.parse import urlsplit

# Single-number IPv4 forms the system resolver accepts (inet_aton semantics):
# decimal "2130706433", hex "0x7f000001" and octal "017700000001" all name
# 127.0.0.1, but ipaddress only parses the dotted-quad spelling.
_NUMERIC_IPV4 = re.compile(r"0x[0-9a-f]+|0[0-7]*|[1-9][0-9]*")


def _numeric_ipv4(host: str) -> ipaddress.IPv4Address | None:
    if not _NUMERIC_IPV4.fullmatch(host):
        return None
    if host.startswith("0x"):
        value = int(host, 16)
    elif len(host) > 1 and host.startswith("0"):
        value = int(host, 8)
    else:
        value = int(host, 10)
    if value > 0xFFFFFFFF:
        return None
    return ipaddress.IPv4Address(value)


def is_loopback(host: str | None) -> bool:
    host = (host or "").strip("[]").lower()
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        numeric = _numeric_ipv4(host)
        return numeric is not None and numeric.is_loopback


def require_secure(url: str, what: str, allow_insecure: bool = False) -> None:
    """Refuse to send a credential over plain http/ws to anything but this machine."""
    u = urlsplit(url)
    if u.scheme in ("http", "ws") and not is_loopback(u.hostname) and not allow_insecure:
        raise ValueError(f"refusing to send {what} in cleartext to {u.scheme}://{u.hostname}; use "
                         f"{'https' if u.scheme == 'http' else 'wss'}, a loopback address or an SSH tunnel "
                         "(or set allow_insecure=True if this network is trusted)")
