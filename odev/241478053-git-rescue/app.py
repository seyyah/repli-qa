"""Yerel arayüz ve JSON API."""
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Request
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from llm_client import OpenRouter
from router import route
from schemas import CATALOG, ROOT, strict_json

STATIC = ROOT / "static"
MAX_BODY = 4096


@asynccontextmanager
async def lifespan(app):
    async with httpx.AsyncClient(follow_redirects=False) as client:
        app.state.provider = OpenRouter.from_env(client)
        yield


app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])
app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.middleware("http")
async def security_headers(request, call_next):
    response = await call_next(request)
    response.headers.update({
        "Content-Security-Policy": (
            "default-src 'self'; object-src 'none'; base-uri 'none'; "
            "frame-ancestors 'none'; form-action 'self'"
        ),
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "no-referrer",
    })
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.get("/")
async def index():
    return FileResponse(STATIC / "index.html")


@app.get("/api/catalog")
async def catalog():
    return [
        {key: clip[key] for key in ("clip_id", "title", "category", "description",
                                   "media_path", "poster_path", "captions_path", "transcript", "duration")}
        for clip in CATALOG.values()
    ]


@app.post("/api/route")
async def select_clip(request: Request):
    if request.headers.get("content-type", "").partition(";")[0].lower() != "application/json":
        return JSONResponse({"error": "JSON gövdesi gerekli."}, status_code=415)
    body = bytearray()
    async for chunk in request.stream():
        if len(body) + len(chunk) > MAX_BODY:
            return JSONResponse({"error": "İstek gövdesi çok büyük."}, status_code=413)
        body.extend(chunk)
    try:
        data = strict_json(bytes(body).decode("utf-8"))
    except (ValueError, RecursionError):
        return JSONResponse({"error": "Geçersiz JSON."}, status_code=400)
    if not isinstance(data, dict) or set(data) != {"query"} or not isinstance(data["query"], str):
        return JSONResponse({"error": "query alanı metin olmalıdır."}, status_code=422)
    return await route(data["query"], request.app.state.provider)


if __name__ == "__main__":
    import argparse

    import uvicorn

    parser = argparse.ArgumentParser(description="Git Acil Servisi sunucusu")
    parser.add_argument("--port", type=int, default=8765, help="Yerel port (varsayılan: 8765)")
    args = parser.parse_args()
    if not 1 <= args.port <= 65535:
        parser.error("--port 1 ile 65535 arasında olmalıdır.")
    uvicorn.run(app, host="127.0.0.1", port=args.port, access_log=False)
