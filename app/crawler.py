"""Breadth-first crawler for ONE site + internal link checker + robots.txt reader."""
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
from urllib.parse import urldefrag, urlsplit
from urllib.robotparser import RobotFileParser

from .http_client import USER_AGENT, Fetcher
from .parser import parse_html
from .urls import site_key

SKIP_EXTENSIONS = (
    ".pdf", ".jpg", ".jpeg", ".png", ".gif", ".svg", ".webp", ".ico", ".zip", ".gz", ".mp4",
    ".mp3", ".css", ".js", ".woff", ".woff2", ".xml", ".json", ".txt", ".doc", ".docx", ".xls", ".xlsx",
)  # not crawled as pages, but still link-checked


class AuditError(Exception):
    """The audit could not be completed (e.g. start page unreachable)."""
    def __init__(self, message: str, status_code: int = 502, code: str = "audit_failed"):
        super().__init__(message)
        self.status_code, self.code = status_code, code


@dataclass
class PageData:
    url: str
    title: Optional[str]
    meta_description: Optional[str]
    h1_count: int
    jsonld_valid: int
    jsonld_invalid: int
    jsonld_types: List[str]


@dataclass
class RobotsInfo:
    url: str
    status: Optional[int]
    parser: Optional[RobotFileParser]  # None => no rules => everything allowed
    error: Optional[str] = None

    @property
    def verifiable(self) -> bool:
        """True if we learned the real state of robots.txt (200, or a clean 4xx = 'no file')."""
        return self.status is not None and self.status < 500

    def allows(self, agent: str, url: str) -> bool:
        return True if self.parser is None else self.parser.can_fetch(agent, url)


@dataclass
class CrawlResult:
    start_url: str
    final_url: str
    pages: List[PageData] = field(default_factory=list)
    link_sources: Dict[str, List[str]] = field(default_factory=dict)      # target -> pages it was found on
    link_status: Dict[str, Tuple[Optional[int], Optional[str]]] = field(default_factory=dict)  # target -> (status, error)
    links_unchecked: int = 0
    skipped_by_robots: List[str] = field(default_factory=list)
    fetch_errors: List[dict] = field(default_factory=list)
    truncated: bool = False
    robots: Optional[RobotsInfo] = None
    duration_seconds: float = 0.0


def canon(url: str) -> str:
    """Key used to decide 'have I seen this URL': drop fragment, lowercase scheme+host."""
    url, _ = urldefrag(url)
    p = urlsplit(url)
    return p._replace(scheme=p.scheme.lower(), netloc=p.netloc.lower(), path=p.path or "/").geturl()


def fetch_robots(fetcher: Fetcher, origin: str) -> RobotsInfo:
    url = origin.rstrip("/") + "/robots.txt"
    res = fetcher.get(url, want="any")
    if res.status == 200 and res.text is not None:
        rp = RobotFileParser()
        rp.parse(res.text.splitlines())
        return RobotsInfo(url, 200, rp)
    # 4xx (e.g. 404) means "no robots.txt" => no restrictions (RFC 9309). 5xx/network => unknown.
    return RobotsInfo(url, res.status, None, res.error)


class Crawler:
    def __init__(self, fetcher: Fetcher, max_pages: int = 20, deadline_seconds: float = 90.0,
                 max_link_checks: int = 200, workers: int = 8):
        self.f, self.max_pages = fetcher, max_pages
        self.deadline, self.max_link_checks, self.workers = deadline_seconds, max_link_checks, workers

    def run(self, start_url: str) -> CrawlResult:
        t0 = time.monotonic()
        first = self.f.get(start_url)
        if first.error or first.status is None:
            raise AuditError(f"Could not reach {start_url}: {first.error}", 502, "site_unreachable")
        if first.status >= 400:
            raise AuditError(f"The start page returned HTTP {first.status}.", 502, "start_page_error")
        if first.text is None:
            raise AuditError(
                f"The start URL did not return an HTML page (content-type: {first.content_type or 'unknown'}).",
                422, "not_html")

        res = CrawlResult(start_url=start_url, final_url=first.url)
        key = site_key(urlsplit(first.url).hostname or "")
        origin = urlsplit(first.url)._replace(path="", query="", fragment="").geturl()
        res.robots = fetch_robots(self.f, origin)

        known_status: Dict[str, int] = {canon(start_url): first.status, canon(first.url): first.status}
        processed = set()
        seen = {canon(start_url), canon(first.url)}
        queue = deque()

        def handle_page(final_url: str, status: int, text: str) -> None:
            if canon(final_url) in processed:
                return  # same page reached via a redirect or alias
            processed.add(canon(final_url))
            parsed = parse_html(text, final_url)
            res.pages.append(PageData(final_url, parsed.title, parsed.meta_description, parsed.h1_count,
                                      parsed.jsonld_valid, parsed.jsonld_invalid, parsed.jsonld_types))
            for link in parsed.links:
                if site_key(urlsplit(link).hostname or "") != key:
                    continue  # external: never requested, never reported
                srcs = res.link_sources.setdefault(canon(link), [])
                if final_url not in srcs:
                    srcs.append(final_url)
                if canon(link) not in seen and not urlsplit(link).path.lower().endswith(SKIP_EXTENSIONS):
                    seen.add(canon(link))
                    queue.append(link)

        handle_page(first.url, first.status, first.text)

        while queue and len(res.pages) < self.max_pages:
            if time.monotonic() - t0 > self.deadline:
                res.truncated = True
                break
            url = queue.popleft()
            if not res.robots.allows(USER_AGENT, url):
                res.skipped_by_robots.append(url)
                continue
            r = self.f.get(url)
            known_status[canon(url)] = r.status or 0
            if r.error:
                res.fetch_errors.append({"url": url, "error": r.error})
                res.link_status[canon(url)] = (None, r.error)
                continue
            known_status[canon(r.url)] = r.status
            if r.status < 400 and r.text is not None:
                handle_page(r.url, r.status, r.text)
        if queue:
            res.truncated = True

        # ---- link checking: every internal link target we did not already fetch as a page ----
        targets = []
        for t in res.link_sources:
            if t in res.link_status:
                continue
            if known_status.get(t):
                res.link_status[t] = (known_status[t], None)
            else:
                targets.append(t)
        res.links_unchecked = max(0, len(targets) - self.max_link_checks)
        targets = targets[: self.max_link_checks]
        with ThreadPoolExecutor(max_workers=self.workers) as pool:
            for t, r in zip(targets, pool.map(self.f.status_of, targets)):
                res.link_status[t] = (r.status, r.error)

        res.duration_seconds = round(time.monotonic() - t0, 2)
        return res
