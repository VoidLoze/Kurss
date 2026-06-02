from gateway.proxy import build_target_url, find_route, RouteConfig


def test_find_route_users():
    route = find_route("/api/users")
    assert route is not None
    assert route.prefix == "/api/users"


def test_find_route_nested():
    route = find_route("/api/products/42")
    assert route is not None
    assert route.prefix == "/api/products"


def test_find_route_unknown():
    assert find_route("/api/orders") is None


def test_build_target_url():
    route = RouteConfig(prefix="/api/users", target_url="http://localhost:8001")
    assert build_target_url(route, "/api/users") == "http://localhost:8001/"
    assert build_target_url(route, "/api/users/5") == "http://localhost:8001/5"
