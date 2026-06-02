from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import httpx
from fastapi import Request, Response

from gateway.config import settings
from gateway.metrics import ACTIVE_CONNECTIONS


@dataclass(frozen=True)
class RouteConfig:
    prefix: str
    target_url: str
    requires_auth: bool = True


ROUTES: list[RouteConfig] = [
    RouteConfig(prefix="/api/users", target_url=settings.users_service_url, requires_auth=True),
    RouteConfig(
        prefix="/api/products",
        target_url=settings.products_service_url,
        requires_auth=True,
    ),
    RouteConfig(prefix="/health/users", target_url=settings.users_service_url, requires_auth=False),
    RouteConfig(
        prefix="/health/products",
        target_url=settings.products_service_url,
        requires_auth=False,
    ),
]

HOP_BY_HOP_HEADERS = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "te",
    "trailers",
    "transfer-encoding",
    "upgrade",
}


def find_route(path: str) -> Optional[RouteConfig]:
    for route in ROUTES:
        if path == route.prefix or path.startswith(f"{route.prefix}/"):
            return route
    return None


def build_target_url(route: RouteConfig, path: str) -> str:
    suffix = path[len(route.prefix) :]
    return f"{route.target_url.rstrip('/')}{suffix or '/'}"


def filter_headers(headers: dict[str, str]) -> dict[str, str]:
    return {
        key: value
        for key, value in headers.items()
        if key.lower() not in HOP_BY_HOP_HEADERS
    }


async def proxy_request(request: Request, route: RouteConfig) -> Response:
    target_url = build_target_url(route, request.url.path)
    query = request.url.query
    if query:
        target_url = f"{target_url}?{query}"

    body = await request.body()
    headers = filter_headers(dict(request.headers))

    ACTIVE_CONNECTIONS.inc()
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            upstream = await client.request(
                method=request.method,
                url=target_url,
                headers=headers,
                content=body,
            )
    finally:
        ACTIVE_CONNECTIONS.dec()

    response_headers = filter_headers(dict(upstream.headers))
    return Response(
        content=upstream.content,
        status_code=upstream.status_code,
        headers=response_headers,
        media_type=upstream.headers.get("content-type"),
    )
