"""FastAPI app: POST /audit  ->  structured JSON. GET / serves a simple web page."""
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from .audit import run_audit
from .crawler import AuditError
from .urls import InvalidURLError

load_dotenv()
app = FastAPI(title="SEO Audit API", version="1.0")
STATIC = Path(__file__).parent / "static"


class AuditRequest(BaseModel):
    url: str = Field(..., description="Website to audit, e.g. https://example.com")
    max_pages: int = Field(20, ge=1, le=100, description="Maximum number of pages to crawl (1-100)")
    use_llm: bool = Field(True, description="Use the LLM to write the action list")


def _err(status: int, code: str, message: str, details=None) -> JSONResponse:
    body = {"error": {"code": code, "message": message}}
    if details:
        body["error"]["details"] = details
    return JSONResponse(status_code=status, content=body)


@app.exception_handler(InvalidURLError)
async def invalid_url_handler(_: Request, exc: InvalidURLError):
    return _err(400, "invalid_url", str(exc))


@app.exception_handler(AuditError)
async def audit_error_handler(_: Request, exc: AuditError):
    return _err(exc.status_code, exc.code, str(exc))


@app.exception_handler(RequestValidationError)
async def validation_handler(_: Request, exc: RequestValidationError):
    details = [{"field": ".".join(str(p) for p in e["loc"] if p != "body"), "problem": e["msg"]} for e in exc.errors()]
    return _err(422, "invalid_request", "Request body is invalid. " + "; ".join(
        f"{d['field'] or 'body'}: {d['problem']}" for d in details), details)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/audit")
def audit(req: AuditRequest):
    # Plain `def` => FastAPI runs it in a worker thread, so the slow crawl doesn't block the server.
    return run_audit(req.url, max_pages=req.max_pages, use_llm=req.use_llm)


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")
