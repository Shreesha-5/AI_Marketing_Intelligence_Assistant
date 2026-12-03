# RESULTS

## Website audited
**https://plausible.io/**

## Why I chose it
Plausible is a real product website. Its pages are server-rendered, so the crawler can read headings, titles and structured data in the HTML. Its robots.txt allows crawlers, and I expected a mixed result worth analysing.

## SEO report
Audited at 2026-12-03T01:53:30+00:00 (UTC). Pages crawled: 30 (limit 30, limit reached - more pages exist).

### Overall SEO score: **80.7 / 100 (grade B)**

| Metric | Weight | Score | Result | Summary |
|---|---|---|---|---|
| Title and meta description | 25 | 38.3 | FAIL | 4 of 30 pages have a title and meta description of the right length. |
| Broken internal links | 25 | 100.0 | PASS | 0 broken internal link target(s) out of 230 unique targets checked; 43 target(s) not checked (limit reached). |
| Single H1 heading per page | 15 | 96.7 | FAIL | 29 of 30 pages have exactly one H1. |
| Structured data (JSON-LD / schema.org) | 20 | 83.3 | PASS | 25 of 30 pages have valid JSON-LD. Types found: Answer, BlogPosting, BreadcrumbList, ContactPoint, FAQPage, ImageObject, ListItem, Organization, Person, PostalAddress, QuantitativeValue, Question, WebPage, WebSite. |
| AI crawler access (robots.txt) | 15 | 100.0 | PASS | 6 of 6 AI crawlers are allowed. |

Overall = weighted average of the five scores. All values above were computed by the crawler, not the LLM.

### Title and meta description - 38.3/100 (FAIL)
- **Why it matters:** The title and description are the headline and blurb shown on Google. Missing or badly sized ones get rewritten or cut off, lowering click-through from search.
- **How measured:** For every crawled HTML page: read the first <title> and <meta name='description'>, collapse whitespace, count characters. Score = share of the 2 checks per page that pass.
- **Pass rule:** Title 30-60 chars and meta description 70-160 chars on every page (limits inclusive).
- **Result:** 4 of 30 pages have a title and meta description of the right length.

Top issues:
- https://plausible.io/: title too long (75 chars)
- https://plausible.io/simple-web-analytics: title too long (79 chars)
- https://plausible.io/simple-web-analytics: meta description too long (169 chars)
- https://plausible.io/lightweight-web-analytics: title too long (79 chars)
- https://plausible.io/lightweight-web-analytics: meta description too long (162 chars)
- https://plausible.io/privacy-focused-web-analytics: title too long (100 chars)
- https://plausible.io/privacy-focused-web-analytics: meta description too long (165 chars)
- https://plausible.io/open-source-website-analytics: title too long (62 chars)
- https://plausible.io/open-source-website-analytics: meta description too long (173 chars)
- https://plausible.io/eu-hosted-web-analytics: title too long (83 chars)
- https://plausible.io/for-ecommerce: title too long (88 chars)
- https://plausible.io/for-ecommerce: meta description too long (201 chars)
- https://plausible.io/for-saas: title too long (82 chars)
- https://plausible.io/for-freelancers-agencies: title too long (81 chars)
- https://plausible.io/for-bloggers-creators: title too long (75 chars)

### Broken internal links - 100.0/100 (PASS)
- **Why it matters:** Broken links send visitors and search crawlers to error pages: lost sales, wasted crawl budget and a signal of a neglected site.
- **How measured:** Every same-site <a href> found on crawled pages is requested (HEAD, falling back to GET). HTTP 4xx/5xx after following redirects = broken. External links are ignored. Score = share of unique internal link targets that work.
- **Pass rule:** Zero broken internal links.
- **Result:** 0 broken internal link target(s) out of 230 unique targets checked; 43 target(s) not checked (limit reached).

### Single H1 heading per page - 96.7/100 (FAIL)
- **Why it matters:** The H1 is the page's main headline. It tells searchers, Google and AI assistants what the page is about; none or several dilutes that message.
- **How measured:** Count non-empty <h1> elements on every crawled page. Score = share of pages with exactly one.
- **Pass rule:** Exactly one non-empty H1 on every page.
- **Result:** 29 of 30 pages have exactly one H1.

Top issues:
- https://plausible.io/plausible.io: 0 H1 headings

### Structured data (JSON-LD / schema.org) - 83.3/100 (PASS)
- **Why it matters:** Schema.org markup states facts (product, price, organisation, FAQ) in a machine-readable way. It enables rich results in Google and gives AI search engines unambiguous facts to quote.
- **How measured:** On every crawled page, find <script type='application/ld+json'> blocks and try to parse each as JSON. A page counts if at least one block parses. Score = share of pages that count.
- **Pass rule:** Good: >= 80% of pages have valid JSON-LD. Needs work: 50-79%. Bad: < 50%.
- **Result:** 25 of 30 pages have valid JSON-LD. Types found: Answer, BlogPosting, BreadcrumbList, ContactPoint, FAQPage, ImageObject, ListItem, Organization, Person, PostalAddress, QuantitativeValue, Question, WebPage, WebSite.

Top issues:
- https://status.plausible.io: no valid JSON-LD
- https://plausible.io/login: no valid JSON-LD
- https://plausible.io/register: no valid JSON-LD
- https://plausible.io/login?return_to=%2Fsites: no valid JSON-LD
- https://plausible.io/plausible.io: no valid JSON-LD

### AI crawler access (robots.txt) - 100.0/100 (PASS)
- **Why it matters:** If robots.txt blocks AI crawlers, ChatGPT, Perplexity and similar tools cannot read or cite the site, so the brand can be absent from AI answers.
- **How measured:** Fetch /robots.txt and test whether each of these user-agents may fetch the home page: GPTBot, OAI-SearchBot, ChatGPT-User, PerplexityBot, ClaudeBot, Google-Extended. Score = share of bots allowed. No robots.txt (404) = everything allowed.
- **Pass rule:** All listed AI crawlers allowed. (Blocking training bots can be a deliberate choice; this metric flags it.)
- **Result:** 6 of 6 AI crawlers are allowed.

## Prioritised action list (source: llm, model gemini:gemini-3.5-flash-lite)

1. **Shorten page titles and meta descriptions** _(effort: low)_
   - Why: Only 4 out of 30 pages currently have titles and descriptions of the right length, resulting in a failing score of 38.3/100.
   - How: Update the page titles and meta descriptions for https://plausible.io/, https://plausible.io/simple-web-analytics, and https://plausible.io/lightweight-web-analytics so they fit within the recommended character limits.
2. **Add an H1 heading to the homepage** _(effort: low)_
   - Why: The page https://plausible.io/plausible.io currently has 0 H1 headings.
   - How: Insert a single main H1 heading into the HTML of https://plausible.io/plausible.io.
3. **Add valid structured data to missing pages** _(effort: medium)_
   - Why: 5 pages currently lack valid JSON-LD structured data, bringing the structured data score down to 83.3/100.
   - How: Add valid JSON-LD schema markup to https://status.plausible.io, https://plausible.io/login, https://plausible.io/register, https://plausible.io/login?return_to=%2Fsites, and https://plausible.io/plausible.io.

Full machine-readable report: `results.json`.
