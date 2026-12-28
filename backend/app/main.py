"""
Operations Intelligence — FastAPI Application Entrypoint.

Serves:
- Read-only analytical & hybrid-RAG REST APIs under /api/*
- Health check endpoint at /api/health
- Compiled React SPA frontend from frontend/dist in single-container production mode
"""

from __future__ import annotations

import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import ensure_database_exists, get_readonly_connection
from app.rag import retrieval_index
from app.routers import audit, copilot, expenses, knowledge, overview, requests as req_router

# Lightweight in-memory sliding-window rate limiter per client IP
_rate_buckets: dict[str, deque[float]] = defaultdict(deque)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    ensure_database_exists()
    retrieval_index.build()
    yield


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Independent proof-of-concept internal business operations, policy intelligence, "
        "expense reconciliation, and internal administrative audit platform. All data is synthetic."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)


@app.middleware("http")
async def security_and_rate_limit_middleware(request: Request, call_next):
    path = request.url.path
    if path.startswith("/api/") and path != "/api/health":
        client_ip = request.client.host if request.client else "unknown"
        bucket_key = f"{client_ip}:{'copilot' if path.startswith('/api/copilot') else 'api'}"
        limit = (
            settings.copilot_rate_limit_per_minute
            if path.startswith("/api/copilot")
            else settings.rate_limit_per_minute
        )
        now = time.time()
        q = _rate_buckets[bucket_key]
        while q and now - q[0] > 60.0:
            q.popleft()
        if len(q) >= limit:
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Rate limit exceeded. Please wait briefly before sending additional requests."
                },
            )
        q.append(now)

    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


@app.get("/api/health", tags=["Health"])
def health_check():
    with get_readonly_connection() as conn:
        emp_cnt = conn.execute("SELECT COUNT(*) FROM employees").fetchone()[0]
        pol_cnt = conn.execute("SELECT COUNT(*) FROM policies").fetchone()[0]
        txn_cnt = conn.execute("SELECT COUNT(*) FROM card_transactions").fetchone()[0]
    retrieval_index.ensure_built()
    return {
        "status": "ok",
        "application": settings.app_name,
        "version": settings.app_version,
        "synthetic_data_only": True,
        "indexed_chunks": len(retrieval_index.chunks),
        "database_records": {
            "employees": emp_cnt,
            "policies": pol_cnt,
            "card_transactions": txn_cnt,
        },
        "gemini_synthesis_enabled": bool(settings.enable_gemini_synthesis and settings.gemini_api_key),
    }


app.include_router(overview.router)
app.include_router(copilot.router)
app.include_router(req_router.router)
app.include_router(expenses.router)
app.include_router(audit.router)
app.include_router(knowledge.router)

# Serve compiled React frontend if frontend/dist exists (single-origin Docker / Render deployment)
_dist_dir: Path = settings.frontend_dist_dir
if _dist_dir.exists() and (_dist_dir / "index.html").exists():
    assets_dir = _dist_dir / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False)
    def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            return JSONResponse(status_code=404, content={"detail": "API route not found."})
        candidate = (_dist_dir / full_path).resolve()
        if candidate.is_file() and str(candidate).startswith(str(_dist_dir.resolve())):
            return FileResponse(str(candidate))
        return FileResponse(str(_dist_dir / "index.html"))
