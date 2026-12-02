"""Extract SEO-relevant facts from one HTML document. Pure function: HTML in, facts out."""
import json
import re
from dataclasses import dataclass, field
from typing import List, Optional
from urllib.parse import urldefrag, urljoin, urlsplit

from bs4 import BeautifulSoup


def clean_text(s: Optional[str]) -> str:
    """Collapse all whitespace runs to one space and trim. Lengths are measured AFTER this."""
    return re.sub(r"\s+", " ", s or "").strip()


@dataclass
class ParsedPage:
    title: Optional[str]
    meta_description: Optional[str]
    h1_count: int
    jsonld_valid: int
    jsonld_invalid: int
    jsonld_types: List[str] = field(default_factory=list)
    links: List[str] = field(default_factory=list)  # absolute http(s) URLs, fragments removed


def _collect_types(node, out: set) -> None:
    if isinstance(node, dict):
        t = node.get("@type")
        if isinstance(t, str):
            out.add(t)
        elif isinstance(t, list):
            out.update(x for x in t if isinstance(x, str))
        for v in node.values():
            _collect_types(v, out)
    elif isinstance(node, list):
        for v in node:
            _collect_types(v, out)


def parse_html(html: str, base_url: str) -> ParsedPage:
    soup = BeautifulSoup(html, "html.parser")

    title = None
    for t in soup.find_all("title"):
        if t.find_parent("svg") is None:  # <title> inside an inline SVG is not the page title
            title = clean_text(t.get_text()) or None
            break

    description = None
    for m in soup.find_all("meta"):
        if (m.get("name") or "").strip().lower() == "description":
            description = clean_text(m.get("content")) or None
            break  # first one wins

    h1_count = sum(1 for h in soup.find_all("h1") if clean_text(h.get_text()))

    valid, invalid, types = 0, 0, set()
    for s in soup.find_all("script", attrs={"type": re.compile(r"^\s*application/ld\+json", re.I)}):
        try:
            data = json.loads(s.string or s.get_text() or "")
        except (ValueError, TypeError):
            invalid += 1
            continue
        valid += 1
        _collect_types(data, types)

    links, seen = [], set()
    for a in soup.find_all("a", href=True):
        href = a["href"].strip()
        if not href or href.startswith("#"):
            continue
        absolute, _ = urldefrag(urljoin(base_url, href))
        if urlsplit(absolute).scheme not in ("http", "https"):  # drops mailto:, tel:, javascript:
            continue
        if absolute not in seen:
            seen.add(absolute)
            links.append(absolute)

    return ParsedPage(title, description, h1_count, valid, invalid, sorted(types), links)
