"""The five SEO metrics + overall score. ALL numbers in the report come from this file, never from the LLM."""
from typing import Dict, List, Optional, Tuple

from .crawler import CrawlResult

TITLE_RANGE = (30, 60)   # characters, inclusive  (from the brief)
DESC_RANGE = (70, 160)   # characters, inclusive  (from the brief)

# Bots that decide whether AI assistants / AI search can read your site.
AI_BOTS = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "PerplexityBot", "ClaudeBot", "Google-Extended"]

# Overall score = weighted average of the five 0-100 metric scores. Weights sum to 100.
WEIGHTS = {
    "title_meta": 25,
    "broken_links": 25,
    "h1_structure": 15,
    "structured_data": 20,
    "ai_crawler_access": 15,
}


def length_status(value: Optional[str], lo: int, hi: int) -> str:
    if not value:
        return "missing"
    n = len(value)
    return "too_short" if n < lo else "too_long" if n > hi else "ok"


def _pct(part: int, whole: int) -> float:
    return round(100.0 * part / whole, 1) if whole else 100.0


def grade(score: float) -> str:
    return "A" if score >= 90 else "B" if score >= 80 else "C" if score >= 70 else "D" if score >= 60 else "F"


# ---------------------------------------------------------------- 1. Title + meta description (mandatory)
def title_meta(c: CrawlResult) -> dict:
    rows, issues, points = [], [], 0
    for p in c.pages:
        ts, ds = length_status(p.title, *TITLE_RANGE), length_status(p.meta_description, *DESC_RANGE)
        points += (ts == "ok") + (ds == "ok")
        rows.append({
            "page": p.url,
            "title": p.title, "title_length": len(p.title) if p.title else 0, "title_status": ts,
            "meta_description": p.meta_description,
            "meta_description_length": len(p.meta_description) if p.meta_description else 0,
            "meta_description_status": ds,
            "passed": ts == "ok" and ds == "ok",
        })
        if ts != "ok":
            issues.append(f"{p.url}: title {ts.replace('_', ' ')} ({len(p.title or '')} chars)")
        if ds != "ok":
            issues.append(f"{p.url}: meta description {ds.replace('_', ' ')} ({len(p.meta_description or '')} chars)")
    n = len(c.pages)
    passing = sum(r["passed"] for r in rows)
    return {
        "id": "title_meta", "name": "Title and meta description",
        "why_it_matters": "The title and description are the headline and blurb shown on Google. Missing or "
                          "badly sized ones get rewritten or cut off, lowering click-through from search.",
        "how_measured": "For every crawled HTML page: read the first <title> and <meta name='description'>, collapse "
                        "whitespace, count characters. Score = share of the 2 checks per page that pass.",
        "pass_rule": f"Title {TITLE_RANGE[0]}-{TITLE_RANGE[1]} chars and meta description {DESC_RANGE[0]}-{DESC_RANGE[1]} "
                     "chars on every page (limits inclusive).",
        "score": _pct(points, 2 * n), "passed": passing == n,
        "summary": f"{passing} of {n} pages have a title and meta description of the right length.",
        "issues": issues[:15], "details": rows,
    }


# ---------------------------------------------------------------- 2. Broken internal links (mandatory)
def broken_links(c: CrawlResult) -> dict:
    broken_pairs, unreachable, ok_targets, broken_targets = [], [], 0, set()
    for target, srcs in c.link_sources.items():
        status, err = c.link_status.get(target, (None, "not checked"))
        if status is not None and status >= 400:
            broken_targets.add(target)
            broken_pairs += [{"page": s, "link": target, "status": status} for s in srcs]
        elif status is None:
            if err != "not checked":
                unreachable += [{"page": s, "link": target, "error": err} for s in srcs]
        else:
            ok_targets += 1
    checked = ok_targets + len(broken_targets)
    return {
        "id": "broken_links", "name": "Broken internal links",
        "why_it_matters": "Broken links send visitors and search crawlers to error pages: lost sales, wasted crawl "
                          "budget and a signal of a neglected site.",
        "how_measured": "Every same-site <a href> found on crawled pages is requested (HEAD, falling back to GET). "
                        "HTTP 4xx/5xx after following redirects = broken. External links are ignored. Score = share of "
                        "unique internal link targets that work.",
        "pass_rule": "Zero broken internal links.",
        "score": _pct(checked - len(broken_targets), checked), "passed": not broken_targets,
        "summary": f"{len(broken_targets)} broken internal link target(s) out of {checked} unique targets checked"
                   + (f"; {len(unreachable)} link(s) unreachable (network error, reported separately)" if unreachable else "")
                   + (f"; {c.links_unchecked} target(s) not checked (limit reached)" if c.links_unchecked else "") + ".",
        "issues": [f"{b['page']} -> {b['link']} (HTTP {b['status']})" for b in broken_pairs[:15]],
        "details": {"broken": broken_pairs, "unreachable": unreachable,
                    "unique_targets_checked": checked, "unchecked_due_to_limit": c.links_unchecked},
    }


# ---------------------------------------------------------------- 3. H1 structure (my choice)
def h1_structure(c: CrawlResult) -> dict:
    rows, good = [], 0
    for p in c.pages:
        ok = p.h1_count == 1
        good += ok
        rows.append({"page": p.url, "h1_count": p.h1_count, "passed": ok})
    n = len(c.pages)
    return {
        "id": "h1_structure", "name": "Single H1 heading per page",
        "why_it_matters": "The H1 is the page's main headline. It tells searchers, Google and AI assistants what the "
                          "page is about; none or several dilutes that message.",
        "how_measured": "Count non-empty <h1> elements on every crawled page. Score = share of pages with exactly one.",
        "pass_rule": "Exactly one non-empty H1 on every page.",
        "score": _pct(good, n), "passed": good == n,
        "summary": f"{good} of {n} pages have exactly one H1.",
        "issues": [f"{r['page']}: {r['h1_count']} H1 headings" for r in rows if not r["passed"]][:15],
        "details": rows,
    }


# ---------------------------------------------------------------- 4. Structured data / JSON-LD (my choice, AI-search signal)
def structured_data(c: CrawlResult) -> dict:
    rows, good, types = [], 0, set()
    for p in c.pages:
        ok = p.jsonld_valid > 0
        good += ok
        types.update(p.jsonld_types)
        rows.append({"page": p.url, "valid_blocks": p.jsonld_valid, "invalid_blocks": p.jsonld_invalid,
                     "types": p.jsonld_types, "passed": ok})
    n = len(c.pages)
    score = _pct(good, n)
    issues = [f"{r['page']}: no valid JSON-LD" + (f" ({r['invalid_blocks']} block(s) failed to parse)" if r["invalid_blocks"] else "")
              for r in rows if not r["passed"]]
    return {
        "id": "structured_data", "name": "Structured data (JSON-LD / schema.org)",
        "why_it_matters": "Schema.org markup states facts (product, price, organisation, FAQ) in a machine-readable way. "
                          "It enables rich results in Google and gives AI search engines unambiguous facts to quote.",
        "how_measured": "On every crawled page, find <script type='application/ld+json'> blocks and try to parse each as "
                        "JSON. A page counts if at least one block parses. Score = share of pages that count.",
        "pass_rule": "Good: >= 80% of pages have valid JSON-LD. Needs work: 50-79%. Bad: < 50%.",
        "score": score, "passed": score >= 80,
        "summary": f"{good} of {n} pages have valid JSON-LD. Types found: {', '.join(sorted(types)) or 'none'}.",
        "issues": issues[:15], "details": rows,
    }


# ---------------------------------------------------------------- 5. AI crawler access (my choice, AI-search signal)
def ai_crawler_access(c: CrawlResult) -> dict:
    r = c.robots
    why = ("If robots.txt blocks AI crawlers, ChatGPT, Perplexity and similar tools cannot read or cite the site, "
           "so the brand can be absent from AI answers.")
    how = ("Fetch /robots.txt and test whether each of these user-agents may fetch the home page: "
           + ", ".join(AI_BOTS) + ". Score = share of bots allowed. No robots.txt (404) = everything allowed.")
    rule = "All listed AI crawlers allowed. (Blocking training bots can be a deliberate choice; this metric flags it.)"
    if r is None or not r.verifiable:
        reason = f"HTTP {r.status}" if r and r.status else (r.error if r else "not fetched")
        return {"id": "ai_crawler_access", "name": "AI crawler access (robots.txt)", "why_it_matters": why,
                "how_measured": how, "pass_rule": rule, "score": 0.0, "passed": False,
                "summary": f"robots.txt could not be fetched ({reason}); AI crawler access could not be verified.",
                "issues": ["robots.txt unavailable - cannot verify AI crawler access"], "details": {"bots": []}}
    home = c.final_url
    bots = [{"bot": b, "allowed": r.allows(b, home)} for b in AI_BOTS]
    allowed = sum(b["allowed"] for b in bots)
    blocked = [b["bot"] for b in bots if not b["allowed"]]
    return {
        "id": "ai_crawler_access", "name": "AI crawler access (robots.txt)", "why_it_matters": why,
        "how_measured": how, "pass_rule": rule,
        "score": _pct(allowed, len(bots)), "passed": not blocked,
        "summary": f"{allowed} of {len(bots)} AI crawlers are allowed"
                   + (f"; blocked: {', '.join(blocked)}." if blocked else "."),
        "issues": [f"robots.txt blocks {b}" for b in blocked],
        "details": {"robots_txt_found": r.status == 200, "bots": bots},
    }


def compute_all(c: CrawlResult) -> Tuple[List[dict], dict]:
    metrics = [title_meta(c), broken_links(c), h1_structure(c), structured_data(c), ai_crawler_access(c)]
    total = sum(WEIGHTS[m["id"]] * m["score"] for m in metrics) / sum(WEIGHTS.values())
    for m in metrics:
        m["weight"] = WEIGHTS[m["id"]]
    overall = {"score": round(total, 1), "grade": grade(total), "weights": dict(WEIGHTS),
               "formula": "weighted average of the five metric scores (each 0-100)"}
    return metrics, overall
