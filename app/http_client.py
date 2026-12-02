"""Small, safe HTTP layer: manual redirects (so every hop is SSRF-checked), size caps, timeouts."""
from dataclasses import dataclass
from typing import Optional
from urllib.parse import urljoin, urlsplit

import httpx

from .urls import InvalidURLError, allow_private_hosts, assert_public_host

USER_AGENT = "SEOAuditBot/1.0 (marketing audit assignment)"
MAX_REDIRECTS = 5
MAX_BODY_BYTES = 2_000_000
REDIRECT_CODES = {301, 302, 303, 307, 308}
HEAD_RETRY_WITH_GET = {400, 403, 405, 501}  # servers that dislike HEAD


@dataclass
class FetchResult:
    url: str                      # final URL after redirects
    status: Optional[int] = None  # None => no HTTP response (network error)
    content_type: str = ""
    text: Optional[str] = None
    error: Optional[str] = None


class Fetcher:
    def __init__(self, timeout: float = 10.0, max_bytes: int = MAX_BODY_BYTES):
        self.max_bytes = max_bytes
        self.client = httpx.Client(
            timeout=timeout,
            follow_redirects=False,
            # Honour HTTP(S)_PROXY for real public sites, but NOT in dev mode (ALLOW_PRIVATE_HOSTS):
            # localhost must never be sent through a proxy, which would answer 502/503 for it.
            trust_env=not allow_private_hosts(),
            headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/xhtml+xml,*/*;q=0.5"},
        )

    def close(self) -> None:
        self.client.close()

    def _request(self, method: str, url: str, want: str) -> FetchResult:
        """want: 'html' (read body if HTML), 'any' (read body always), 'none' (never read body)."""
        current = url
        for _ in range(MAX_REDIRECTS + 1):
            try:
                if urlsplit(current).scheme not in ("http", "https"):
                    return FetchResult(current, error="redirected to a non-http URL")
                assert_public_host(urlsplit(current).hostname or "")
                with self.client.stream(method, current) as r:
                    if r.status_code in REDIRECT_CODES and r.headers.get("location"):
                        current = urljoin(current, r.headers["location"])
                        continue
                    ctype = r.headers.get("content-type", "")
                    text = None
                    is_html = "html" in ctype.lower()
                    if method == "GET" and (want == "any" or (want == "html" and is_html)):
                        buf = bytearray()
                        for chunk in r.iter_bytes():
                            buf.extend(chunk)
                            if len(buf) >= self.max_bytes:
                                break
                        try:
                            text = bytes(buf).decode(r.encoding or "utf-8", errors="replace")
                        except LookupError:
                            text = bytes(buf).decode("utf-8", errors="replace")
                    return FetchResult(current, r.status_code, ctype, text)
            except InvalidURLError as e:
                return FetchResult(current, error=f"blocked: {e}")
            except httpx.HTTPError as e:
                return FetchResult(current, error=f"{type(e).__name__}: {e}"[:200])
        return FetchResult(current, error="too many redirects")

    def get(self, url: str, want: str = "html") -> FetchResult:
        return self._request("GET", url, want)

    def status_of(self, url: str) -> FetchResult:
        """Cheap status check for link checking: HEAD, falling back to GET if HEAD is refused."""
        res = self._request("HEAD", url, "none")
        if res.status in HEAD_RETRY_WITH_GET:
            res = self._request("GET", url, "none")
        return res
