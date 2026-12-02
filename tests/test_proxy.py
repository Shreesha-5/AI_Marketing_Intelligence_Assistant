"""Regression test for: tests failing with HTTP 503 on machines that have HTTP_PROXY set."""
from fastapi.testclient import TestClient

from app.main import app


def test_local_audit_ignores_proxy_env_in_dev_mode(serve, monkeypatch):
    base = serve()
    monkeypatch.setenv("HTTP_PROXY", "http://127.0.0.1:9")   # a dead proxy: would give 502/503 if used
    monkeypatch.setenv("http_proxy", "http://127.0.0.1:9")
    monkeypatch.delenv("NO_PROXY", raising=False)
    r = TestClient(app).post("/audit", json={"url": base, "use_llm": False})
    assert r.status_code == 200 and r.json()["crawl"]["pages_crawled"] == 3
