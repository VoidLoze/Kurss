from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import JSONResponse, PlainTextResponse
from pydantic import BaseModel

from gateway.auth import authenticate_user, create_access_token, get_current_user, resolve_user_from_header
from gateway.config import settings
from gateway.metrics import RequestTimer, metrics_collector
from gateway.proxy import find_route, proxy_request
from gateway.rate_limit import RateLimiter, SlidingWindowLimiter, TokenBucketLimiter


def build_rate_limiter() -> RateLimiter:
    if settings.rate_limit_strategy == "sliding_window":
        return SlidingWindowLimiter(
            max_requests=settings.sliding_window_max_requests,
            window_seconds=settings.sliding_window_size_seconds,
        )
    return TokenBucketLimiter(
        capacity=settings.token_bucket_capacity,
        refill_rate=settings.token_bucket_refill_rate,
    )


rate_limiter = build_rate_limiter()


@asynccontextmanager
async def lifespan(_: FastAPI):
    yield


app = FastAPI(
    title="API Gateway",
    description=(
        "Высокопроизводительный API-шлюз с JWT-аутентификацией, "
        "rate limiting (token bucket / sliding window), маршрутизацией и метриками."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int


class GatewayInfo(BaseModel):
    name: str
    version: str
    rate_limit_strategy: str
    routes: list[dict[str, Any]]


@app.get("/", response_model=GatewayInfo)
async def root() -> GatewayInfo:
    from gateway.proxy import ROUTES

    return GatewayInfo(
        name="API Gateway",
        version="1.0.0",
        rate_limit_strategy=settings.rate_limit_strategy,
        routes=[
            {"prefix": route.prefix, "target": route.target_url, "auth": route.requires_auth}
            for route in ROUTES
        ],
    )


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "api-gateway"}


@app.post("/auth/login", response_model=TokenResponse)
async def login(payload: LoginRequest) -> TokenResponse:
    user = authenticate_user(payload.username, payload.password)
    if not user:
        metrics_collector.record_auth_failure("invalid_credentials")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    token = create_access_token({"sub": user["username"], "role": user["role"]})
    return TokenResponse(
        access_token=token,
        expires_in=settings.jwt_expire_minutes * 60,
    )


@app.get("/auth/me")
async def me(current_user: dict = Depends(get_current_user)) -> dict:
    return current_user


@app.get("/metrics")
async def metrics_prometheus() -> PlainTextResponse:
    return PlainTextResponse(
        content=metrics_collector.prometheus_metrics().decode("utf-8"),
        media_type="text/plain; version=0.0.4; charset=utf-8",
    )


@app.get("/metrics/summary")
async def metrics_summary() -> dict:
    snapshot = metrics_collector.get_snapshot()
    return {
        "total_requests": snapshot.total_requests,
        "rate_limit_hits": snapshot.rate_limit_hits,
        "auth_failures": snapshot.auth_failures,
        "requests_by_route": snapshot.requests_by_route,
        "requests_by_status": snapshot.requests_by_status,
        "rate_limit_strategy": settings.rate_limit_strategy,
    }


def get_client_key(request: Request) -> str:
    auth = request.headers.get("authorization", "")
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()[:32] or "anonymous"
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    if request.client:
        return request.client.host
    return "anonymous"


@app.middleware("http")
async def gateway_middleware(request: Request, call_next):
    path = request.url.path

    if path in {"/", "/health", "/docs", "/openapi.json", "/redoc"}:
        return await call_next(request)
    if path.startswith("/auth/"):
        return await call_next(request)
    if path.startswith("/metrics"):
        return await call_next(request)

    timer = RequestTimer()
    route = find_route(path)

    if route is None:
        metrics_collector.record_request(request.method, "unknown", 404, timer.elapsed)
        return JSONResponse(status_code=404, content={"detail": "Route not found"})

    client_key = get_client_key(request)
    limit_result = rate_limiter.check(client_key)
    if not limit_result.allowed:
        metrics_collector.record_rate_limit(limit_result.strategy)
        metrics_collector.record_request(request.method, route.prefix, 429, timer.elapsed)
        headers = {
            "X-RateLimit-Limit": str(limit_result.limit),
            "X-RateLimit-Remaining": str(limit_result.remaining),
            "Retry-After": str(int(limit_result.retry_after or 1)),
        }
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded", "strategy": limit_result.strategy},
            headers=headers,
        )

    if route.requires_auth:
        try:
            resolve_user_from_header(request.headers.get("authorization"))
        except HTTPException as exc:
            metrics_collector.record_auth_failure("missing_or_invalid_token")
            metrics_collector.record_request(request.method, route.prefix, exc.status_code, timer.elapsed)
            return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    response = await proxy_request(request, route)
    response.headers["X-RateLimit-Limit"] = str(limit_result.limit)
    response.headers["X-RateLimit-Remaining"] = str(limit_result.remaining)
    response.headers["X-RateLimit-Strategy"] = limit_result.strategy

    metrics_collector.record_request(
        request.method,
        route.prefix,
        response.status_code,
        timer.elapsed,
    )
    return response
