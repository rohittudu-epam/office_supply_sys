import os
import logging
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api_gateway")

AUTH_SERVICE_URL = os.getenv("AUTH_SERVICE_URL", "http://localhost:8001")
REQUEST_SERVICE_URL = os.getenv("REQUEST_SERVICE_URL", "http://localhost:8002")
INVENTORY_SERVICE_URL = os.getenv("INVENTORY_SERVICE_URL", "http://localhost:8003")
HISTORY_SERVICE_URL = os.getenv("HISTORY_SERVICE_URL", "http://localhost:8004")

ROUTE_MAP = {
    "/api/auth": AUTH_SERVICE_URL,
    "/api/requests": REQUEST_SERVICE_URL,
    "/api/inventory": INVENTORY_SERVICE_URL,
    "/api/history": HISTORY_SERVICE_URL,
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.client = httpx.AsyncClient(timeout=30.0)
    yield
    await app.state.client.aclose()


app = FastAPI(title="API Gateway", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _resolve_upstream(path: str) -> tuple[str, str] | None:
    for prefix, upstream in ROUTE_MAP.items():
        if path.startswith(prefix):
            downstream_path = path[len(prefix):]
            if not downstream_path:
                downstream_path = "/"
            return upstream, downstream_path
    return None


@app.api_route("/api/{path:path}", methods=["GET", "POST", "PUT", "PATCH", "DELETE"])
async def proxy(request: Request, path: str):
    full_path = f"/api/{path}"
    resolved = _resolve_upstream(full_path)
    if not resolved:
        return Response(content='{"detail":"Route not found"}', status_code=404, media_type="application/json")

    upstream_url, downstream_path = resolved

    # Map /api/auth/* -> /auth/*, /api/requests/* -> /requests/*, etc.
    service_prefix = full_path.split("/")[2]  # auth, requests, inventory, history
    target_url = f"{upstream_url}/{service_prefix}{downstream_path}"

    headers = dict(request.headers)
    headers.pop("host", None)

    body = await request.body()

    client: httpx.AsyncClient = request.app.state.client
    try:
        resp = await client.request(
            method=request.method,
            url=target_url,
            headers=headers,
            content=body,
            params=dict(request.query_params),
        )
    except httpx.ConnectError:
        return Response(
            content='{"detail":"Service unavailable"}',
            status_code=503,
            media_type="application/json",
        )

    return Response(
        content=resp.content,
        status_code=resp.status_code,
        media_type=resp.headers.get("content-type", "application/json"),
    )


@app.get("/health")
async def health():
    return {"status": "ok", "service": "api_gateway"}
