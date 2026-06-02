import pytest
from httpx import ASGITransport, AsyncClient

from gateway.main import app
from services.products_service import app as products_app
from services.users_service import app as users_app


@pytest.fixture
async def users_client():
    transport = ASGITransport(app=users_app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture
async def products_client():
    transport = ASGITransport(app=products_app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.fixture
async def gateway_client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.mark.asyncio
async def test_users_service_health(users_client):
    response = await users_client.get("/health")
    assert response.status_code == 200
    assert response.json()["service"] == "users-service"


@pytest.mark.asyncio
async def test_products_service_list(products_client):
    response = await products_client.get("/")
    assert response.status_code == 200
    assert response.json()["count"] == 3


@pytest.mark.asyncio
async def test_gateway_health(gateway_client):
    response = await gateway_client.get("/health")
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_gateway_login(gateway_client):
    response = await gateway_client.post(
        "/auth/login",
        json={"username": "admin", "password": "admin123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_gateway_login_invalid(gateway_client):
    response = await gateway_client.post(
        "/auth/login",
        json={"username": "admin", "password": "wrong"},
    )
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_gateway_unknown_route(gateway_client):
    response = await gateway_client.get("/api/unknown")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_gateway_metrics_summary(gateway_client):
    response = await gateway_client.get("/metrics/summary")
    assert response.status_code == 200
    assert "total_requests" in response.json()
