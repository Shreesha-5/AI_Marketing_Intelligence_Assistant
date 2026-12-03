# DECISIONS

## Assumptions (and why)
1. **"Top 5 metrics" = 5 in total**, the 2 mandatory + 3 chosen. Chosen: single H1, JSON-LD structured data, AI-crawler access (robots.txt) - the last two are AI-search signals.
2. **Overall score** (undefined in brief) = weighted average of the five 0-100 metric scores: title/meta 25, broken links 25, JSON-LD 20, H1 15, AI access 15. Weights are my judgement, shown in every response.
3. **Pass rules are per page; a site passes only if every page passes.** Lengths are counted in characters after collapsing whitespace and decoding HTML entities; bounds are inclusive (30 and 60 pass).
4. **Crawl scope** (undefined): same-site BFS from the given URL, default 20 pages (max 100), 90 s deadline. `www.x.com` = `x.com`; other subdomains are external. Pages disallowed for our bot in robots.txt are not crawled.
5. **Broken link** = internal `<a href>` whose final status (after redirects) is 4xx/5xx; HEAD first, GET if HEAD is refused. Network failures/timeouts are listed separately as "unreachable", not "broken", because the brief defines broken as 4xx/5xx.
6. **No JavaScript execution.** Sites that build pages in the browser would show false failures, so the chosen site must be server-rendered.
7. **SSRF protection** (not in brief): the API fetches arbitrary URLs, so private/internal addresses are rejected, including on redirects. Dev/test only: `ALLOW_PRIVATE_HOSTS=1`.
8. **LLM = Gemini (native API).** `REQUIRE_LLM=1` makes an LLM failure an explicit HTTP 503 so a non-LLM list is never passed off as LLM output. With it unset, a labelled rule-based fallback keeps the audit alive.

## Unclear or missing in the brief, and how I resolved it
- First target choice: I first tried a large retail site (myntra.com). The crawl timed out, likely because of bot protection and JavaScript-built pages. I chose a smaller server-rendered site, since a crawler without JavaScript would give misleading results on the first one.
- "Pass rule" for a whole site vs a page: see 3. "Good/bad" for my metrics: thresholds written in each metric's `pass_rule`.
- Whether blocking AI bots is bad: it can be deliberate (training opt-out). I flag it, never call it an error; bots mix training (GPTBot) and search/answer (OAI-SearchBot, PerplexityBot) crawlers.
- robots.txt unreachable (5xx): AI access cannot be verified, so it scores 0 with an explicit message rather than assuming "allowed".
- LLM input contains text from the audited site (prompt-injection risk): wrapped in `<data>` tags and declared untrusted; the LLM output is schema-validated and cannot touch metrics.
- First target choice: I first tried a large retail site (myntra.com). The crawl timed out, likely because of bot protection and JavaScript-built pages. I chose a smaller server-rendered site, because a crawler without JavaScript would give misleading results on the first one.
- First target choice: I first tried a large retail site (myntra.com). The crawl timed out, likely because of bot protection and JavaScript-built pages. I chose a smaller server-rendered site, because a crawler without JavaScript would give misleading results on the first one.

## Three choices I would most want to revisit
1. **Score weights and thresholds** (80% JSON-LD, one H1) are opinion, not evidence; I would calibrate them against rankings or ask the marketing team.
2. **Crawling only 20-30 pages** samples the site; large sites need priority (sitemap.xml, important pages first) and a background job instead of a request that waits.
3. **Python's robotparser** ignores `*`/`$` wildcards in paths; fine for the root-path bot check, but a stricter parser is needed for full fidelity.
