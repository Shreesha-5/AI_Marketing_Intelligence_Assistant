"""CLI:  python -m app.cli https://example.com [--max-pages 20] [--no-llm] [--json]"""
import argparse
import json
import sys

from dotenv import load_dotenv

from .audit import run_audit
from .crawler import AuditError
from .urls import InvalidURLError


def main(argv=None) -> int:
    load_dotenv()
    ap = argparse.ArgumentParser(description="SEO audit of a product website")
    ap.add_argument("url")
    ap.add_argument("--max-pages", type=int, default=20)
    ap.add_argument("--no-llm", action="store_true")
    ap.add_argument("--json", action="store_true", help="print raw JSON")
    a = ap.parse_args(argv)
    try:
        r = run_audit(a.url, max_pages=a.max_pages, use_llm=not a.no_llm)
    except (InvalidURLError, AuditError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    if a.json:
        print(json.dumps(r, indent=2))
        return 0
    print(f"SEO audit: {r['final_url']}\nOverall: {r['overall']['score']}/100 (grade {r['overall']['grade']})  "
          f"- {r['crawl']['pages_crawled']} pages crawled\n")
    for m in r["metrics"]:
        print(f"[{'PASS' if m['passed'] else 'FAIL'}] {m['name']}: {m['score']}/100 - {m['summary']}")
    print(f"\nAction list ({r['action_plan']['source']}):")
    for x in r["action_plan"]["actions"]:
        print(f"  {x['priority']}. {x['title']}\n     why: {x['why']}\n     how: {x['how']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
