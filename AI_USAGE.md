# AI_USAGE

## Tools and what I used them for
- **Claude** (chat, with code execution): designed the architecture, wrote the first draft of the crawler, metrics, API, UI, tests and docs; ran the tests and CLI in a sandbox.
- **Gemini (Google AI Studio free tier) inside the app**: only to write the action list from findings; metrics and score never come from it.

## Cases where the AI was wrong or gave a poor answer (and how it was noticed)
1. **Shell command failed silently.** `mkdir -p app/static tests scripts` written with `{a,b}` brace expansion created a literal folder named `{app` (the shell was not bash), then `touch app/__init__.py` failed. Noticed from the `touch` error and the odd `ls` output.
2. **A vacuous test.** The AI wrote an assertion ending in `... or True` for the redirect-loop case, so the test could never fail. Noticed on review of why all 41 tests passed on the first run; I fixed it and did a mutation check (changing the title limit from 60 to 70 made a test fail, as it should).
3. **A cleanup command killed its own shell.** `pkill -f "9100"` matched the command line of the very shell running it, and an earlier run with background servers hung until the 300 s timeout. Noticed from the empty output/timeout; fixed with `setsid nohup` and `timeout`.
4. **No internet in the AI's sandbox.** It could not crawl a real site or call Gemini, so the live call was unverified until I ran `scripts/check_llm.py`, and `RESULTS.md` came from running `scripts/generate_results.py` myself.

5. **Tests passed for the AI but failed on my machine.** The AI reported "45 passed" from its sandbox; on my laptop 16 failed with `start page returned HTTP 503`. Cause: my shell had an `HTTP_PROXY` variable, httpx sent localhost requests through it, and the proxy answered 503. Noticed by reading the pytest output (even a closed port returned 503, which pointed at something between the crawler and the server). Fixed by isolating tests from proxy env vars, disabling proxy use in dev mode, and adding a regression test.
6. **Stale model name.** The AI hard-coded `gemini-2.5-flash` from memory. Gemini model names change, and Google's docs now list 3.x models as current. Noticed when my Gemini call returned 503 on a model I had configured, which made me check the docs. Fix: configurable `LLM_MODEL`, retry, and fallback chain.

## One part I wrote or checked without AI, and why
> **EDIT THIS - it must be true for you.** Example: "I read the title/meta length rule and the 5 metric formulas by hand and recomputed the overall score on a calculator, because the numbers are the core of the product."

## What I would improve with one more day
Crawl priority from sitemap.xml; a background job + progress for large sites; compare against a previous audit; a mobile-friendliness/page-speed metric; an end-to-end test against a real LLM; wildcard-aware robots parsing.
