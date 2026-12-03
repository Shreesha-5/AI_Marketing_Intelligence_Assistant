**#Demo video**:https://drive.google.com/drive/folders/1OMDLlCP4D72_1PueHw0yWMResnBzdoyk?usp=drive_link


# AI Marketing Intelligence Assistant - SEO Audit

Enter a product website URL. The app crawls it and reports **five SEO metrics + an overall score** (all computed by
code), then asks an LLM to turn the findings into a **short prioritised action list**.

## 1. Setup (about 5 minutes)

Requires Python 3.10+.

```bash
git clone https://github.com/Shreesha-5/AI_Marketing_Intelligence_Assistant seo-audit && cd seo-audit
python -m venv .venv
source .venv/bin/activate            # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env                 # Windows: copy .env.example .env
```

**Enable Gemini (free):**
1. Go to <https://aistudio.google.com/apikey>, sign in with a Google account, click *Create API key*.
2. Open `.env` and set `GEMINI_API_KEY=<your key>` (leave `REQUIRE_LLM=1`: if Gemini fails you get an explicit error, never a silent non-LLM list).
3. Check it works: `python scripts/check_llm.py` should print `OK - real LLM replied ...`.
   Overloaded model (503)? The app retries and falls back through `LLM_FALLBACK_MODELS`. A 404 means the model name was retired: pick a stable name from <https://ai.google.dev/gemini-api/docs/models> and set `LLM_MODEL` in `.env`.

Other providers (Groq, Ollama) are supported via `LLM_PROVIDER=openai` (see `.env.example`).
--I ran my audit with `LLM_MODEL=gemini-4-hydrogen` (model names change; see .env.example for the defaults).

## 2. Run

```bash
uvicorn app.main:app --reload --port 8000
```
- **Web page:** open <http://localhost:8000>, enter a URL, click *Run audit*.
- **API:** `curl -X POST http://localhost:8000/audit -H "content-type: application/json" -d '{"url":"https://example.com","max_pages":20}'`
- **CLI:** `python -m app.cli https://example.com --max-pages 20` (add `--json` for raw JSON, `--no-llm` to skip the LLM)
- **Interactive API docs:** <http://localhost:8000/docs>
- **Generate RESULTS.md for your chosen site:**
  `python scripts/generate_results.py https://SITE --why "your reasons" --max-pages 30`

## 3. Tests

```bash
python -m pytest -q        # 51 tests, offline (they crawl a fake website on localhost; Gemini request/response handling is checked with a stand-in HTTP layer - the live Gemini call is checked by `scripts/check_llm.py`), about 8 s
```
Covers valid input, invalid input (bad scheme, empty, missing field, out-of-range, private hosts, unreachable site, 404
start page, non-HTML), edge cases (redirect loop, robots.txt 503/missing/disallow, crawl limit, boundary lengths,
duplicate/aliased pages, external links ignored) and proof that the LLM cannot change metrics.

## 4. API

`POST /audit` body: `{"url": "https://...", "max_pages": 20 (1-100, optional), "use_llm": true (optional)}`

Response (abridged): `{url, final_url, audited_at, overall:{score,grade,weights}, metrics:[{id,name,why_it_matters,how_measured,
pass_rule,score,passed,summary,issues,details}], action_plan:{source,model,note,actions:[{priority,title,why,how,metric,effort}]}, crawl:{...}}`

Errors are always `{"error":{"code","message"}}`:
| Status | code | When |
|---|---|---|
| 400 | `invalid_url` | empty, bad scheme (ftp:, javascript:), credentials, bad port, private/internal host |
| 422 | `invalid_request` | missing `url`, `max_pages` out of range / wrong type |
| 422 | `not_html` | start URL is not an HTML page |
| 502 | `site_unreachable` / `start_page_error` | DNS/connection/timeout failure, or start page returns 4xx/5xx |

## 5. The five metrics

| # | Metric (weight) | Why it matters | How measured | Good / bad |
|---|---|---|---|---|
| 1 | **Title + meta description** (25) - mandatory | Headline and blurb in Google results; drives clicks | First `<title>` and `<meta name=description>` per page, whitespace collapsed, characters counted | Title 30-60, description 70-160 (inclusive) on every page |
| 2 | **Broken internal links** (25) - mandatory | Lost visitors, wasted crawl budget | Each same-site `<a href>` requested (HEAD, GET fallback); final status 4xx/5xx = broken; reported with the page it was found on | Zero broken |
| 3 | **Single H1** (15) | Tells people, Google and AI what the page is about | Count non-empty `<h1>` per page | Exactly one on every page |
| 4 | **JSON-LD structured data** (20) | Rich results; unambiguous facts for AI search to cite | Parse each `application/ld+json` block; page counts if one parses | >= 80% of pages good; 50-79% needs work; < 50% bad |
| 5 | **AI crawler access** (15) | If AI bots are blocked the brand can be absent from ChatGPT/Perplexity answers | Read `/robots.txt`; check GPTBot, OAI-SearchBot, ChatGPT-User, PerplexityBot, ClaudeBot, Google-Extended | All allowed (no robots.txt = allowed) |

Each metric score is 0-100. **Overall = weighted average** using the weights above.

## 6. Architecture

```
Browser / CLI / curl
        |  POST /audit {url}
   app/main.py        FastAPI: validation, JSON error handlers, serves the web page
        |
   app/audit.py       orchestrator
     |-- app/urls.py        normalise URL, SSRF guard (public hosts only)
     |-- app/http_client.py HTTP with manual redirects (each hop SSRF-checked), size cap, timeouts
     |-- app/crawler.py     BFS crawl of one site, robots.txt, concurrent internal link check  -> CrawlResult
     |-- app/parser.py      HTML -> title, description, H1 count, JSON-LD, links
     |-- app/metrics.py     CrawlResult -> 5 metrics + weighted score      (ONLY source of numbers)
     '-- app/llm.py         findings text -> validated action list (fallback if LLM missing/bad)
```
Key rule: `metrics` and `overall` are finished **before** the LLM is called, and the LLM output is stored in a separate
`action_plan` field after schema validation, so it can never alter a value.

## 7. Known limitations
No JavaScript rendering (use server-rendered sites); samples up to `max_pages` pages; sequential crawl; robots.txt
wildcards in paths are not interpreted; automated tests never call Google, so verify the live call with `scripts/check_llm.py`.
See `DECISIONS.md` and `AI_USAGE.md`.
