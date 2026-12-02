"""Gemini resilience: retry on overload, fall through to the next model, but fail fast on a bad key."""
import httpx
import pytest

from app import llm

OK = {"candidates": [{"content": {"parts": [{"text": '{"actions":[{"title":"A"}]}'}]}}]}


def resp(status, payload=None):
    return httpx.Response(status, json=payload or {"error": {"message": "x"}}, request=httpx.Request("POST", "https://g.test"))


@pytest.fixture(autouse=True)
def _env(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    monkeypatch.setenv("LLM_MODEL", "model-a")
    monkeypatch.setenv("LLM_FALLBACK_MODELS", "model-b")
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)


def test_overloaded_model_is_retried_then_next_model_used(monkeypatch):
    calls = []

    def fake_post(url, **kw):
        calls.append(url.split("/models/")[1].split(":")[0])
        return resp(503) if "model-a" in url else resp(200, OK)

    monkeypatch.setattr(httpx, "post", fake_post)
    assert "actions" in llm._post_chat("f")
    assert calls == ["model-a", "model-a", "model-b"] and llm._used.model == "model-b"


def test_transient_error_recovers_on_retry_of_same_model(monkeypatch):
    seq = iter([resp(503), resp(200, OK)])
    monkeypatch.setattr(httpx, "post", lambda url, **kw: next(seq))
    llm._post_chat("f")
    assert llm._used.model == "model-a"


def test_bad_key_fails_fast_without_trying_other_models(monkeypatch):
    calls = []
    monkeypatch.setattr(httpx, "post", lambda url, **kw: calls.append(url) or resp(403))
    with pytest.raises(httpx.HTTPStatusError):
        llm._post_chat("f")
    assert len(calls) == 1


def test_all_models_down_raises(monkeypatch):
    monkeypatch.setattr(httpx, "post", lambda url, **kw: resp(503))
    with pytest.raises(httpx.HTTPStatusError):
        llm._post_chat("f")


def test_timeout_is_retried_then_next_model_used(monkeypatch):
    calls = []

    def fake_post(url, **kw):
        calls.append(url.split("/models/")[1].split(":")[0])
        if "model-a" in url:
            raise httpx.ReadTimeout("slow")
        return resp(200, OK)

    monkeypatch.setattr(httpx, "post", fake_post)
    llm._post_chat("f")
    assert calls == ["model-a", "model-a", "model-b"] and llm._used.model == "model-b"
