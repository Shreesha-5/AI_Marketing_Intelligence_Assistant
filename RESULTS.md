# RESULTS

## Website audited
**https://plausible.io/**

## Why I chose it
Plausible is a real product website. Its pages are server-rendered, so the crawler can read headings, titles and structured data in the HTML. Its robots.txt allows crawlers, and I expected a mixed result worth analysing.

## SEO report
Audited at 2026-12-03T02:24:08+00:00 (UTC). Pages crawled: 30 (limit 30, limit reached - more pages exist).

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

## Prioritised action list (source: llm, model gemini:gemini-4-hydrogen)

1. **Shorten overly long page titles and search descriptions** _(effort: medium)_
   - Why: Only 4 of 30 pages have a title and meta description of the right length (score 38.3/100). When titles or search descriptions are too long, Google cuts them off in search results, making your links less appealing to click.
   - How: Edit your page titles and descriptions in your website settings to make them shorter and punchier, starting with the homepage (75-character title), the simple web analytics page (79-character title and 169-character description), and the lightweight web analytics page (79-character title and 162-character description), then review the rest of your 30 pages.
2. **Add a single main heading to the page missing one** _(effort: low)_
   - Why: While 29 of 30 pages have exactly one main heading (H1), the page at https://plausible.io/plausible.io has 0 H1 headings. A single clear main heading helps both visitors and search engines quickly understand the page topic.
   - How: Open https://plausible.io/plausible.io in your page editor and add one clear main headline formatted as an H1 heading.
3. **Add behind-the-scenes search labels to the pages missing them** _(effort: medium)_
   - Why: Although 25 of 30 pages have valid structured data (JSON-LD), the remaining audited pages (status.plausible.io, /login, /register, /login?return_to=%2Fsites, and /plausible.io) have none. Adding these labels gives search engines clearer context about what each page is for.
   - How: Have your web team add valid structured data (such as basic WebPage labels) to those listed pages where appropriate so your site has consistent coverage.

Full machine-readable report: `results.json`.
