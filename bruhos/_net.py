"""Small network helpers shared by brains and bodies."""

from __future__ import annotations

import ipaddress
import urllib.request
from urllib.parse import urlsplit


def is_loopback(host: str | None) -> bool:
    host = (host or "").strip("[]").lower()
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def require_secure(url: str, what: str, allow_insecure: bool = False) -> None:
    """Refuse to send a credential over plain http/ws to anything but this machine."""
    u = urlsplit(url)
    if u.scheme in ("http", "ws") and not is_loopback(u.hostname) and not allow_insecure:
        raise ValueError(f"refusing to send {what} in cleartext to {u.scheme}://{u.hostname}; use "
                         f"{'https' if u.scheme == 'http' else 'wss'}, a loopback address or an SSH tunnel "
                         "(or set allow_insecure=True if this network is trusted)")


class LoopbackProxyHandler(urllib.request.ProxyHandler):
    """Never send loopback requests through a proxy.

    ``require_secure`` lets a credential travel in cleartext to loopback precisely because it
    stays on this machine. urllib's default proxy handling breaks that promise: with
    ``http_proxy`` set and no matching ``no_proxy``, a request to 127.0.0.1 is rerouted to the
    proxy host with its Authorization header in cleartext (and the local server never sees it).
    External URLs keep using the configured proxy.
    """

    def proxy_open(self, req, proxy, type):
        if is_loopback(urlsplit(req.full_url).hostname):
            return None
        return super().proxy_open(req, proxy, type)
