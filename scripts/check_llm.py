"""Verify your Gemini key + model work BEFORE running a full audit:   python scripts/check_llm.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dotenv import load_dotenv  # noqa: E402

load_dotenv()
from app import llm  # noqa: E402

provider, base, key, model, _ = llm._config()
print(f"provider={provider} model={model} key={'set' if key else 'MISSING'}")
if not key:
    sys.exit("No key. Put GEMINI_API_KEY=... in .env (get one free at https://aistudio.google.com/apikey)")
try:
    raw = llm._post_chat("- [title_meta] Title and meta description: FAIL, score 50/100. 1 of 3 pages are ok.")
    acts = llm.parse_actions(raw)
    print(f"Model that answered: {getattr(llm._used, 'model', model)}")
    print("OK - real LLM replied with", len(acts), "action(s). First:", acts[0]["title"])
except Exception as e:
    body = getattr(getattr(e, "response", None), "text", "")
    sys.exit(f"FAILED: {type(e).__name__}: {e}\n{body[:400]}\nTip: 401/403 = bad key; 404 = model names changed - set LLM_MODEL in .env to a stable model from https://ai.google.dev/gemini-api/docs/models")
