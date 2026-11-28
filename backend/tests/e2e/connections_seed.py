"""API-backed helper for spec 008 mentor connections in E2E scripts."""

import http.cookiejar
import json
import os
import urllib.error
import urllib.request

DEFAULT_BASE = os.getenv("MENTORA_E2E_BASE", "http://127.0.0.1:3039")


class _Session:
    def __init__(self, base: str):
        self.base = base.rstrip("/")
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar())
        )

    def request(self, path: str, method: str = "GET", body: dict | None = None):
        data = None if body is None else json.dumps(body).encode("utf-8")
        headers = {"Content-Type": "application/json"} if body is not None else {}
        req = urllib.request.Request(
            f"{self.base}/api{path}", data=data, headers=headers, method=method
        )
        try:
            with self.opener.open(req, timeout=10) as resp:
                raw = resp.read().decode("utf-8")
                return resp.status, (json.loads(raw) if raw else None)
        except urllib.error.HTTPError as exc:
            raw = exc.read().decode("utf-8")
            return exc.code, (json.loads(raw) if raw else None)

    def login(self, user_id: str) -> None:
        status, data = self.request("/demo/login", "POST", {"user_id": user_id})
        if status != 200:
            raise RuntimeError(f"demo login failed for {user_id}: {status} {data}")


def clear_connections(
    learners: list[str],
    mentor_id: str | None = None,
    base: str | None = None,
) -> None:
    """Withdraw/remove any pending or accepted connections for the given learners."""
    url = base or os.getenv("MENTORA_E2E_BASE", DEFAULT_BASE)
    for learner_id in learners:
        session = _Session(url)
        session.login(learner_id)
        status, items = session.request("/connections")
        if status != 200 or not isinstance(items, list):
            raise RuntimeError(f"list connections failed: {status} {items}")
        for item in items:
            if mentor_id and item["mentor"]["id"] != mentor_id:
                continue
            if item["status"] in ("pending", "accepted"):
                del_status, del_body = session.request(
                    f"/connections/{item['id']}", "DELETE"
                )
                if del_status != 204:
                    raise RuntimeError(
                        f"delete connection {item['id']} failed: {del_status} {del_body}"
                    )


def accept_pending(mentor_id: str, learner_id: str, base: str | None = None) -> dict:
    """Sign in as mentor and accept the pending connection request from learner."""
    url = base or os.getenv("MENTORA_E2E_BASE", DEFAULT_BASE)
    mentor = _Session(url)
    mentor.login(mentor_id)
    status, items = mentor.request("/connections")
    if status != 200 or not isinstance(items, list):
        raise RuntimeError(f"mentor list connections failed: {status} {items}")
    target = next(
        (
            c
            for c in items
            if c["learner"]["id"] == learner_id and c["status"] == "pending"
        ),
        None,
    )
    if not target:
        raise RuntimeError(
            f"No pending connection from {learner_id} to {mentor_id}: {items}"
        )
    acc_status, acc_data = mentor.request(f"/connections/{target['id']}/accept", "POST")
    if acc_status != 200:
        raise RuntimeError(f"accept failed: {acc_status} {acc_data}")
    return acc_data


def accept_connections(
    _context, pairs: list[tuple[str, str]], base: str | None = None
) -> None:
    """Ensure every (learner, mentor) pair has an accepted connection via the real API."""
    url = base or os.getenv("MENTORA_E2E_BASE", DEFAULT_BASE)
    for learner_id, mentor_id in pairs:
        learner = _Session(url)
        learner.login(learner_id)
        status, conn = learner.request(
            "/connections",
            "POST",
            {"mentor_id": mentor_id, "message": "", "course": ""},
        )
        if status not in (200, 201):
            raise RuntimeError(
                f"request connection failed ({learner_id}->{mentor_id}): {status} {conn}"
            )
        if conn["status"] == "pending":
            mentor = _Session(url)
            mentor.login(mentor_id)
            acc_status, acc_data = mentor.request(
                f"/connections/{conn['id']}/accept", "POST"
            )
            if acc_status != 200:
                raise RuntimeError(f"accept connection failed: {acc_status} {acc_data}")
