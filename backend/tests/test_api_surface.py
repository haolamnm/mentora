"""Checks that cover the whole API at once, so a new route cannot be forgotten."""

import pytest
from helpers import login

from mentora import main

PUBLIC = {
    "/api/health",
    "/api/auth/providers",
    "/api/auth/config",
    "/api/auth/google/start",
    "/api/auth/google/callback",
    "/api/auth/onboarding",
    "/api/auth/logout",
    "/api/logout",
    "/api/demo/accounts",
    "/api/demo/login",
}
ROUTES = [
    (method.upper(), path)
    for path, item in main.app.openapi()["paths"].items()
    for method in item
]
PRIVATE = [route for route in ROUTES if route[1] not in PUBLIC]
UNKNOWN = "00000000-0000-0000-0000-000000000000"


def address(path: str) -> str:
    while "{" in path:
        path = path[: path.index("{")] + UNKNOWN + path[path.index("}") + 1 :]
    return path


def test_the_public_list_names_real_routes():
    assert PUBLIC <= {path for _, path in ROUTES}
    assert len(PRIVATE) > 40


@pytest.mark.parametrize(("method", "path"), PRIVATE)
def test_every_other_route_needs_a_session(client, method, path):
    client.cookies.clear()
    answer = client.request(method, address(path))
    assert answer.status_code == 401, answer.text


@pytest.mark.parametrize(
    ("method", "path"), [r for r in PRIVATE if "/admin" in r[1] or "moderation" in r[1]]
)
@pytest.mark.parametrize("who", ["learner-tri", "mentor-hao"])
def test_administrator_routes_refuse_other_roles(client, who, method, path):
    login(client, who)
    body = {
        "action": "suspend",
        "outcome": "approved",
        "reason": "Not an administrator",
    }
    if "moderation" in path:
        body = {"action": "hide", "reason": "Not an administrator"}
    if "decision" in path:
        body = {"outcome": "approved", "reason": "Not an administrator"}
    if path.endswith("/status"):
        body = {"action": "suspend", "reason": "Not an administrator"}
    answer = client.request(method, address(path), json=body)
    assert answer.status_code == 403, answer.text


@pytest.mark.parametrize(
    ("method", "path"), [r for r in PRIVATE if r[0] in {"POST", "PUT", "DELETE"}]
)
def test_changes_from_another_website_are_refused(client, method, path):
    login(client)
    answer = client.request(
        method, address(path), headers={"Origin": "https://evil.example"}
    )
    assert answer.status_code == 403, answer.text


def test_answers_are_never_cached(client):
    login(client)
    assert client.get("/api/me").headers["cache-control"] == "no-store"
