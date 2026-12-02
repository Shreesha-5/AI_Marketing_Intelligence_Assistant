"""URL validation and SSRF protection.

The API accepts a URL from the outside world and then makes HTTP requests to it.
Without checks, someone could ask us to "audit" http://localhost:5432 or a cloud
metadata address (http://169.254.169.254) and read internal data (SSRF).
So: only http/https, no credentials, and the host must resolve to a PUBLIC IP.
"""
import ipaddress
import os
import socket
from urllib.parse import urlsplit, urlunsplit


class InvalidURLError(ValueError):
    """The URL supplied by the caller is not acceptable."""


def allow_private_hosts() -> bool:
    # Read at call time (not import time) so tests can toggle it.
    return os.getenv("ALLOW_PRIVATE_HOSTS", "").strip().lower() in {"1", "true", "yes"}


def normalize_input_url(raw: str) -> str:
    """Turn user input into a clean absolute http(s) URL, or raise InvalidURLError."""
    raw = (raw or "").strip()
    if not raw:
        raise InvalidURLError("URL is empty.")
    if len(raw) > 2048:
        raise InvalidURLError("URL is too long (max 2048 characters).")
    if any(c.isspace() for c in raw):
        raise InvalidURLError("URL must not contain spaces.")
    if "://" not in raw:
        raw = "https://" + raw  # 'example.com' is a reasonable thing for a marketer to type
    parts = urlsplit(raw)
    if parts.scheme.lower() not in ("http", "https"):
        raise InvalidURLError("Only http:// and https:// URLs are supported.")
    if not parts.hostname:
        raise InvalidURLError("URL has no host name.")
    if parts.username or parts.password:
        raise InvalidURLError("URLs containing credentials are not allowed.")
    try:
        _ = parts.port
    except ValueError:
        raise InvalidURLError("URL has an invalid port.")
    if "." not in parts.hostname and not allow_private_hosts():
        raise InvalidURLError("Host name looks incomplete (expected something like example.com).")
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(), parts.path or "/", parts.query, ""))


def assert_public_host(hostname: str) -> None:
    """Raise InvalidURLError if hostname resolves to a non-public address."""
    if allow_private_hosts():
        return
    try:
        infos = socket.getaddrinfo(hostname, None)
    except socket.gaierror:
        return  # can't resolve: the fetch will fail later with a clear "unreachable" error
    for info in infos:
        ip = ipaddress.ip_address(info[4][0].split("%")[0])
        if not ip.is_global:
            raise InvalidURLError(
                "That host resolves to a private or internal address; only public websites can be audited."
            )


def site_key(host: str) -> str:
    """Comparison key for 'same site': lowercase, no trailing dot, no leading www."""
    host = (host or "").lower().rstrip(".")
    return host[4:] if host.startswith("www.") else host
