"""Discovery relevance ordering must hold across pages (SCRUM-109, SCRUM-60).

Ranking is computed over *all* matching mentors before the page is cut. A
database-side ``ORDER BY available_slots LIMIT/OFFSET`` (the PR #69 approach) would
hide the strongest matches on a later page, because here relevance and slot count
point in opposite directions.
"""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from helpers import login

from mentora.core.db import db

GOAL = "graph algorithms"
STRONG_NO_SLOTS = [
    "rk-strong-a",
    "rk-strong-b",
    "rk-strong-c",
]  # goal 30 + availability 0 = 30
STRONG_ONE_SLOT = "rk-strong-d"  # goal 30 + availability 10 = 40
WEAK_MANY_SLOTS = [f"rk-weak-{n}" for n in range(1, 6)]  # goal 0 + availability 10 = 10


def _mentor(conn, mentor_id, course, bio, slots):
    conn.execute(
        "INSERT INTO users(id,name,role,onboarded_at) VALUES (%s,%s,'mentor',now())",
        (mentor_id, mentor_id),
    )
    conn.execute(
        """INSERT INTO mentor_profiles(user_id,bio,courses,subjects,school_level,published)
        VALUES (%s,%s,ARRAY[%s],ARRAY['computer science'],'university',true)""",
        (mentor_id, bio, course),
    )
    start = datetime.now(timezone.utc) + timedelta(days=3)
    for n in range(slots):
        conn.execute(
            "INSERT INTO slots(id,mentor_id,starts_at,ends_at) VALUES (%s,%s,%s,%s)",
            (
                str(uuid4()),
                mentor_id,
                start + timedelta(hours=n),
                start + timedelta(hours=n + 1),
            ),
        )


@pytest.fixture()
def ranked_pool(client):
    with db() as conn:
        for mentor_id in STRONG_NO_SLOTS:
            _mentor(conn, mentor_id, "cs500", "graph algorithms", 0)
        _mentor(conn, STRONG_ONE_SLOT, "cs500", "graph algorithms", 1)
        for mentor_id in WEAK_MANY_SLOTS:
            _mentor(conn, mentor_id, "art101", "watercolour painting", 6)
    login(client)
    return client


def _all_pages(client, limit):
    items, offset, total = [], 0, None
    while total is None or offset < total:
        page = client.get(
            "/api/mentors",
            params={"course": "cs500", "goal": GOAL, "limit": limit, "offset": offset},
        )
        assert page.status_code == 200
        body = page.json()
        total = body["total"]
        items.extend(body["items"])
        offset += limit
    return items, total


def _full_order(client):
    """No course filter, so strong and weak mentors share one result set."""
    body = client.get("/api/mentors", params={"goal": GOAL, "limit": 50}).json()
    return [row["user_id"] for row in body["items"]]


@pytest.mark.parametrize("limit", [1, 2, 3, 4])
def test_pages_concatenate_to_the_one_globally_ranked_list(ranked_pool, limit):
    expected = _full_order(ranked_pool)
    seen, offset = [], 0
    while offset < len(expected):
        page = ranked_pool.get(
            "/api/mentors", params={"goal": GOAL, "limit": limit, "offset": offset}
        ).json()
        assert page["total"] == len(expected)
        seen.extend(row["user_id"] for row in page["items"])
        offset += limit
    assert seen == expected  # no duplicate, no missing row, same order
    assert len(set(seen)) == len(seen)


def test_strongest_matches_come_first_even_with_the_fewest_slots(ranked_pool):
    first_page = ranked_pool.get(
        "/api/mentors", params={"goal": GOAL, "limit": 2}
    ).json()["items"]
    # The only 40-point mentor, then the first 30-point one by id tie-break, although
    # every 10-point mentor has more open slots than either.
    assert [row["user_id"] for row in first_page] == [STRONG_ONE_SLOT, "rk-strong-a"]
    assert [row["match"]["score"] for row in first_page] == [40, 30]
    assert all(row["available_slots"] <= 1 for row in first_page)

    order = _full_order(ranked_pool)
    assert order[:5] == [STRONG_ONE_SLOT, *STRONG_NO_SLOTS, order[4]]
    scores = [
        row["match"]["score"]
        for row in ranked_pool.get(
            "/api/mentors", params={"goal": GOAL, "limit": 50}
        ).json()["items"]
    ]
    assert scores == sorted(scores, reverse=True)


def test_equal_scores_break_ties_by_user_id_and_are_stable(ranked_pool):
    first = _full_order(ranked_pool)
    second = _full_order(ranked_pool)
    assert first == second
    weak = [uid for uid in first if uid in WEAK_MANY_SLOTS]
    assert weak == sorted(weak)


def test_filtered_pagination_keeps_total_and_order(ranked_pool):
    items, total = _all_pages(ranked_pool, 1)
    assert total == 4 and len(items) == 4
    assert [row["user_id"] for row in items] == [STRONG_ONE_SLOT, *STRONG_NO_SLOTS]
