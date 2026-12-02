"""Run the audit on your chosen website and write RESULTS.md (+ results.json).

    python scripts/generate_results.py https://example.com --why "I chose it because ..." --max-pages 30
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dotenv import load_dotenv  # noqa: E402

from app.audit import run_audit  # noqa: E402


def main():
    load_dotenv()
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--why", required=True, help="Why you chose this website (write it in your own words)")
    ap.add_argument("--max-pages", type=int, default=30)
    a = ap.parse_args()

    r = run_audit(a.url, max_pages=a.max_pages, use_llm=True)
    Path("results.json").write_text(json.dumps(r, indent=2))

    L = [f"# RESULTS", "", "## Website audited", f"**{r['final_url']}**", "", "## Why I chose it", a.why, "",
         "## SEO report", f"Audited at {r['audited_at']} (UTC). Pages crawled: {r['crawl']['pages_crawled']} "
         f"(limit {r['crawl']['max_pages']}{', limit reached - more pages exist' if r['crawl']['truncated'] else ''}).", "",
         f"### Overall SEO score: **{r['overall']['score']} / 100 (grade {r['overall']['grade']})**", "",
         "| Metric | Weight | Score | Result | Summary |", "|---|---|---|---|---|"]
    for m in r["metrics"]:
        L.append(f"| {m['name']} | {m['weight']} | {m['score']} | {'PASS' if m['passed'] else 'FAIL'} | {m['summary']} |")
    L += ["", "Overall = weighted average of the five scores. All values above were computed by the crawler, not the LLM.", ""]
    for m in r["metrics"]:
        L += [f"### {m['name']} - {m['score']}/100 ({'PASS' if m['passed'] else 'FAIL'})",
              f"- **Why it matters:** {m['why_it_matters']}", f"- **How measured:** {m['how_measured']}",
              f"- **Pass rule:** {m['pass_rule']}", f"- **Result:** {m['summary']}", ""]
        if m["issues"]:
            L += ["Top issues:"] + [f"- {i}" for i in m["issues"]] + [""]
    ap_ = r["action_plan"]
    L += [f"## Prioritised action list (source: {ap_['source']}{', model ' + ap_['model'] if ap_['model'] else ''})", ""]
    if ap_["note"]:
        L += [f"_Note: {ap_['note']}_", ""]
    for x in ap_["actions"]:
        L += [f"{x['priority']}. **{x['title']}**" + (f" _(effort: {x['effort']})_" if x["effort"] else ""),
              f"   - Why: {x['why']}", f"   - How: {x['how']}"]
    L += ["", "Full machine-readable report: `results.json`.", ""]
    Path("RESULTS.md").write_text("\n".join(L))
    print("Wrote RESULTS.md and results.json")


if __name__ == "__main__":
    main()
