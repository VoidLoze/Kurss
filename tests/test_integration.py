import pytest
from httpx import ASGITransport, AsyncClient
from starlette.requests import Request

from gateway.main import app
from gateway.proxy import RouteConfig
from services.users_service import app as users_app


@pytest.fixture
async def gateway_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.mark.asyncio
async def test_protected_route_without_token(gateway_client):
    response = await gateway_client.get("/api/users")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_protected_route_with_token(monkeypatch, gateway_client):
    users_transport = ASGITransport(app=users_app)

    async def mock_proxy_request(request: Request, route: RouteConfig):
        async with AsyncClient(transport=users_transport, base_url="http://test") as client:
            upstream = await client.get("/")
        from fastapi import Response

        return Response(
            content=upstream.content,
            status_code=upstream.status_code,
            media_type="application/json",
        )

    monkeypatch.setattr("gateway.main.proxy_request", mock_proxy_request)

    login = await gateway_client.post(
        "/auth/login",
        json={"username": "admin", "password": "admin123"},
    )
    token = login.json()["access_token"]

    response = await gateway_client.get(
        "/api/users",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    assert response.json()["count"] == 3
    assert "X-RateLimit-Limit" in response.headers
