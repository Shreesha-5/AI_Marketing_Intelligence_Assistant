"""Tests of OUR Gemini client code: request shape and response parsing, using a stand-in HTTP layer.
(They do not call Google. The live call is checked with `python scripts/check_llm.py`.)"""
import httpx
import pytest
from fastapi.testclient import TestClient

from app import llm
from app.main import app

client = TestClient(app)


class FakeResp:
    def __init__(self, payload): self.payload = payload
    def raise_for_status(self): pass
    def json(self): return self.payload


def test_gemini_request_uses_native_endpoint_key_header_and_parses_reply(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k123")
    monkeypatch.delenv("LLM_PROVIDER", raising=False)
    seen = {}

    def fake_post(url, headers=None, json=None, timeout=None):
        seen.update(url=url, headers=headers, body=json)
        return FakeResp({"candidates": [{"content": {"parts": [{"text": '{"actions":[{"title":"A"}]}'}]}}]})

    monkeypatch.setattr(httpx, "post", fake_post)
    out = llm._post_chat("findings text")
    assert out == '{"actions":[{"title":"A"}]}'
    assert seen["url"].startswith("https://generativelanguage.googleapis.com/v1beta/models/") and seen["url"].endswith(":generateContent")
    assert seen["headers"]["x-goog-api-key"] == "k123"
    assert seen["body"]["contents"][0]["parts"][0]["text"] == "findings text"
    assert seen["body"]["generationConfig"]["responseMimeType"] == "application/json"


def test_strict_mode_returns_503_instead_of_fake_list_when_llm_fails(serve, monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setenv("REQUIRE_LLM", "1")
    monkeypatch.setattr(llm, "_post_chat", lambda f: (_ for _ in ()).throw(httpx.ConnectError("down")))
    r = client.post("/audit", json={"url": serve()})
    assert r.status_code == 503 and r.json()["error"]["code"] == "llm_unavailable"


def test_strict_mode_without_key_is_503(serve, monkeypatch):
    monkeypatch.setenv("REQUIRE_LLM", "1")
    assert client.post("/audit", json={"url": serve()}).status_code == 503


def test_strict_mode_still_allows_explicit_use_llm_false(serve, monkeypatch):
    monkeypatch.setenv("REQUIRE_LLM", "1")
    assert client.post("/audit", json={"url": serve(), "use_llm": False}).status_code == 200
