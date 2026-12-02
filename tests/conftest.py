"""A tiny fake website served on localhost so tests are fast, offline and deterministic."""
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

T_OK = "A perfectly sized page title here"                      # 33 chars
D_OK = "A meta description that is comfortably within the allowed range of seventy to one sixty."  # ~88
D_LONG = "x" * 170

def page(title=None, desc=None, h1=1, jsonld=None, links=()):
    head = ""
    if title is not None:
        head += f"<title>{title}</title>"
    if desc is not None:
        head += f'<meta name="description" content="{desc}">'
    if jsonld is not None:
        head += f'<script type="application/ld+json">{jsonld}</script>'
    body = "".join("<h1>Heading</h1>" for _ in range(h1)) + "".join(f'<a href="{l}">link</a>' for l in links)
    return f"<html><head>{head}</head><body>{body}</body></html>"

SITE = {
    "/": (200, {}, page(T_OK, D_OK, 1, '{"@context":"https://schema.org","@type":"Organization","name":"Acme"}',
                        ["/about", "/pricing", "/missing", "/boom", "/file.pdf", "/redir", "http://other-site.invalid/dead",
                         "mailto:hi@acme.test", "#top", "/about#team"])),
    "/about": (200, {}, page("About", None, 2, None, ["/", "/missing"])),
    "/pricing": (200, {}, page(T_OK, D_LONG, 0, "{not valid json", ["/"])),
    "/missing": (404, {}, "Not found"),
    "/boom": (500, {}, "Server error"),
    "/file.pdf": (200, {"Content-Type": "application/pdf"}, "%PDF-1.4"),
    "/redir": (301, {"Location": "/about"}, ""),
    "/robots.txt": (200, {"Content-Type": "text/plain"}, "User-agent: GPTBot\nDisallow: /\n"),
}


def make_handler(site):
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _serve(self, send_body):
            status, headers, body = site.get(self.path.split("?")[0], (404, {}, "Not found"))
            headers = dict(headers)
            headers.setdefault("Content-Type", "text/html; charset=utf-8")
            data = body.encode()
            self.send_response(status)
            for k, v in headers.items():
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if send_body:
                self.wfile.write(data)

        def do_GET(self):
            self._serve(True)

        def do_HEAD(self):
            self._serve(False)
    return H


@pytest.fixture
def serve(monkeypatch):
    """serve(site_dict) -> base URL. Private hosts are allowed ONLY inside tests."""
    monkeypatch.setenv("ALLOW_PRIVATE_HOSTS", "1")
    # Isolate tests from the developer's machine: no real LLM key, and no HTTP proxy for localhost.
    for v in ("LLM_API_KEY", "GEMINI_API_KEY", "REQUIRE_LLM", "LLM_PROVIDER", "LLM_MODEL", "LLM_FALLBACK_MODELS",
              "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "http_proxy", "https_proxy", "all_proxy"):
        monkeypatch.delenv(v, raising=False)
    monkeypatch.setenv("NO_PROXY", "127.0.0.1,localhost")
    servers = []

    def _serve(site=None):
        srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(site or SITE))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        servers.append(srv)
        return f"http://127.0.0.1:{srv.server_address[1]}"

    yield _serve
    for s in servers:
        s.shutdown()
        s.server_close()
