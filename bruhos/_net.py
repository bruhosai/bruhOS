"""Small network helpers shared by brains and bodies."""

from __future__ import annotations

import ipaddress
from urllib.parse import urlsplit


def _dotted_inet_aton(host: str) -> ipaddress.IPv4Address | None:
    """Parse a dotted inet_aton spelling with hex/octal parts, e.g. 0x7f.0.0.1.

    The system resolver maps such spellings onto the address they name
    (0x7f.0.0.1 and 0177.1 are both 127.0.0.1), but ipaddress only parses the
    dotted-decimal spelling. All-decimal forms are left to ipaddress and the
    short dotted-decimal handling, so at least one part must be hex (0x...)
    or octal (a leading 0). The last part spans the remaining bytes, as in
    inet_aton: a.b, a.b.c and a.b.c.d are all accepted, with bounds checked
    so an overflowing part is foreign, not wrapped onto loopback.
    """
    parts = host.split(".")
    if len(parts) not in (2, 3, 4):
        return None
    nums: list[int] = []
    non_decimal = False
    for part in parts:
        if not part or len(part) > 10:
            return None
        if part.startswith("0x"):
            digits, base = part[2:], 16
            non_decimal = True
            if not digits or any(c not in "0123456789abcdef" for c in digits):
                return None
        elif len(part) > 1 and part.startswith("0"):
            digits, base = part, 8
            non_decimal = True
            if any(c not in "01234567" for c in digits):
                return None
        else:
            digits, base = part, 10
            if not digits.isascii() or not digits.isdigit():
                return None
        nums.append(int(digits, base))
    if not non_decimal:
        return None
    if any(n > 255 for n in nums[:-1]) or nums[-1] >= 256 ** (5 - len(parts)):
        return None
    value = nums[-1]
    for i, n in enumerate(nums[:-1]):
        value |= n << (8 * (3 - i))
    return ipaddress.IPv4Address(value)


def is_loopback(host: str | None) -> bool:
    host = (host or "").strip("[]").lower()
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        addr = _dotted_inet_aton(host)
        return addr is not None and addr.is_loopback


def require_secure(url: str, what: str, allow_insecure: bool = False) -> None:
    """Refuse to send a credential over plain http/ws to anything but this machine."""
    u = urlsplit(url)
    if u.scheme in ("http", "ws") and not is_loopback(u.hostname) and not allow_insecure:
        raise ValueError(f"refusing to send {what} in cleartext to {u.scheme}://{u.hostname}; use "
                         f"{'https' if u.scheme == 'http' else 'wss'}, a loopback address or an SSH tunnel "
                         "(or set allow_insecure=True if this network is trusted)")
