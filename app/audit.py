"""Orchestrator: URL in -> structured audit dict out."""
from datetime import datetime, timezone
from urllib.parse import urlsplit

from .crawler import Crawler
from .http_client import Fetcher
from .llm import build_action_plan
from .metrics import compute_all
from .urls import assert_public_host, normalize_input_url


def run_audit(raw_url: str, max_pages: int = 20, use_llm: bool = True, fetcher: Fetcher = None) -> dict:
    url = normalize_input_url(raw_url)                 # raises InvalidURLError
    assert_public_host(urlsplit(url).hostname or "")   # raises InvalidURLError
    fetcher = fetcher or Fetcher()
    try:
        crawl = Crawler(fetcher, max_pages=max_pages).run(url)   # raises AuditError
    finally:
        fetcher.close()
    metrics, overall = compute_all(crawl)
    plan = build_action_plan(metrics, overall, use_llm)
    checked = sum(1 for s, e in crawl.link_status.values() if s is not None)
    return {
        "url": url,
        "final_url": crawl.final_url,
        "audited_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "overall": overall,
        "metrics": metrics,
        "action_plan": plan,
        "crawl": {
            "pages_crawled": len(crawl.pages), "max_pages": max_pages, "truncated": crawl.truncated,
            "skipped_by_robots": crawl.skipped_by_robots, "fetch_errors": crawl.fetch_errors,
            "internal_link_targets_checked": checked, "internal_link_targets_unchecked": crawl.links_unchecked,
            "duration_seconds": crawl.duration_seconds,
        },
        "note": "Metric values and the overall score are computed by the crawler. The LLM only writes action_plan.",
    }
