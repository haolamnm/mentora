"""Administrator credential review (S4-16 / UC-10).

Seeded accounts: ``mentor-hao`` submits evidence, ``admin-demo`` decides, and
``learner-tri`` proves that non-administrators never reach the queue.
"""

from uuid import uuid4

from helpers import login

from mentora.core.db import db

EVIDENCE = "Bachelor of Science transcript, synthetic test evidence."
UNKNOWN_CREDENTIAL = str(uuid4())


def submit(client, kind="degree", evidence=EVIDENCE):
    return client.post(
        "/api/mentors/me/credentials", json={"kind": kind, "evidence": evidence}
    )


def submit_ok(client, kind="degree"):
    response = submit(client, kind)
    assert response.status_code == 201, response.text
    return response.json()


def decide(client, credential_id, outcome="approved", reason="Evidence checked."):
    return client.post(
        f"/api/admin/credentials/{credential_id}/decision",
        json={"outcome": outcome, "reason": reason},
    )


def audit_rows(credential_id):
    with db() as conn:
        return conn.execute(
            """SELECT credential_id,mentor_id,decided_by,outcome,reason
            FROM credential_decisions WHERE credential_id=%s""",
            (credential_id,),
        ).fetchall()


def test_mentor_submits_evidence_and_sees_only_their_own_claims(client):
    login(client, "mentor-hao")
    created = submit_ok(client)
    assert created["status"] == "pending"
    assert created["mentor_id"] == "mentor-hao"
    assert created["decision_reason"] is None

    listing = client.get("/api/mentors/me/credentials")
    assert listing.status_code == 200
    body = listing.json()
    assert body["credential_status"] == "pending"
    assert [item["id"] for item in body["items"]] == [created["id"]]

    # A second kind is a separate claim; the review status stays pending overall.
    submit_ok(client, kind="certificate")
    assert len(client.get("/api/mentors/me/credentials").json()["items"]) == 2

    # The public boundary shows the derived status, never the evidence.
    login(client)
    public = client.get("/api/mentors/mentor-hao").json()
    assert public["credential_status"] == "pending"
    assert "evidence" not in public


def test_a_second_pending_claim_of_the_same_kind_is_a_conflict(client):
    login(client, "mentor-hao")
    submit_ok(client)
    duplicate = submit(client)
    assert duplicate.status_code == 409, duplicate.text
    assert duplicate.json()["detail"]["code"] == "credential_pending"
    assert len(client.get("/api/mentors/me/credentials").json()["items"]) == 1


def test_only_mentors_submit_credentials(client):
    login(client)  # learner-tri
    assert submit(client).status_code == 403
    assert client.get("/api/mentors/me/credentials").status_code == 403

    login(client, "admin-demo")
    assert submit(client).status_code == 403


def test_evidence_is_validated_before_it_is_stored(client):
    login(client, "mentor-hao")
    assert submit(client, evidence="no").status_code == 422
    assert submit(client, evidence="x" * 2001).status_code == 422
    assert submit(client, kind="diploma").status_code == 422
    # A rejected body never reaches the queue.
    login(client, "admin-demo")
    assert client.get("/api/admin/credentials").json()["total"] == 0


def test_non_administrators_cannot_read_the_queue_or_decide(client):
    login(client, "mentor-hao")
    created = submit_ok(client)
    assert client.get("/api/admin/credentials").status_code == 403
    denied = decide(client, created["id"])
    assert denied.status_code == 403
    assert denied.json()["detail"]["code"] == "admin_required"

    login(client)  # learner-tri
    assert client.get("/api/admin/credentials").status_code == 403
    assert decide(client, created["id"]).status_code == 403

    # Anonymous requests never resolve an identity at all.
    client.cookies.clear()
    assert client.get("/api/admin/credentials").status_code == 401

    # The claim is still pending: a denied decision changed nothing.
    login(client, "mentor-hao")
    assert (
        client.get("/api/mentors/me/credentials").json()["items"][0]["status"]
        == "pending"
    )


def test_administrator_approval_verifies_the_mentor_and_records_the_audit(client):
    login(client, "mentor-hao")
    created = submit_ok(client)

    # A Google account carries an email; the queue is where contact is legitimate.
    with db() as conn:
        conn.execute("UPDATE users SET email='hao@example.test' WHERE id='mentor-hao'")

    login(client, "admin-demo")
    queue = client.get("/api/admin/credentials").json()
    assert queue["total"] == 1
    item = queue["items"][0]
    assert item["mentor_id"] == "mentor-hao"
    assert item["evidence"] == EVIDENCE  # administrators do see the evidence
    assert item["mentor_email"] == "hao@example.test"

    decision = decide(client, created["id"], "approved", "Degree verified.")
    assert decision.status_code == 200, decision.text
    body = decision.json()
    assert body["outcome"] == "approved"
    assert body["decided_by"] == "admin-demo"
    assert body["credential_status"] == "verified"
    assert body["reason"] == "Degree verified."
    assert body["decided_at"]

    # The decision is append-only evidence, not just a mutated column.
    rows = audit_rows(created["id"])
    assert len(rows) == 1
    assert rows[0]["decided_by"] == "admin-demo"
    assert rows[0]["outcome"] == "approved"
    assert rows[0]["reason"] == "Degree verified."

    # The queue now only holds what is still pending.
    assert client.get("/api/admin/credentials").json()["total"] == 0
    assert (
        client.get("/api/admin/credentials", params={"status": "approved"}).json()[
            "total"
        ]
        == 1
    )

    login(client)  # any signed-in user sees the verified badge
    assert (
        client.get("/api/mentors/mentor-hao").json()["credential_status"] == "verified"
    )


def test_repeat_and_invalid_decisions_are_rejected(client):
    login(client, "mentor-hao")
    created = submit_ok(client)

    login(client, "admin-demo")
    assert (
        decide(client, created["id"], "approved", "First decision.").status_code == 200
    )

    repeated = decide(client, created["id"], "rejected", "Changed my mind.")
    assert repeated.status_code == 409, repeated.text
    assert repeated.json()["detail"]["code"] == "already_decided"

    # One decision exists; the repeated attempt did not overwrite it.
    rows = audit_rows(created["id"])
    assert [row["outcome"] for row in rows] == ["approved"]

    assert decide(client, UNKNOWN_CREDENTIAL).status_code == 404
    assert decide(client, "not-a-uuid").status_code == 422


def test_decision_input_is_a_closed_set(client):
    login(client, "mentor-hao")
    created = submit_ok(client)
    login(client, "admin-demo")
    assert decide(client, created["id"], outcome="maybe").status_code == 422
    assert decide(client, created["id"], reason="ok").status_code == 422
    assert decide(client, created["id"], reason="x" * 1001).status_code == 422


def test_rejection_is_visible_to_the_mentor_but_not_the_public(client):
    login(client, "mentor-hao")
    created = submit_ok(client)

    login(client, "admin-demo")
    rejected = decide(client, created["id"], "rejected", "Evidence is unreadable.")
    assert rejected.status_code == 200, rejected.text
    assert rejected.json()["credential_status"] == "rejected"

    login(client, "mentor-hao")
    own = client.get("/api/mentors/me/credentials").json()
    assert own["credential_status"] == "rejected"
    assert own["items"][0]["decision_reason"] == "Evidence is unreadable."

    login(client)  # the public badge carries no reviewer reasoning
    public = client.get("/api/mentors/mentor-hao").json()
    assert public["credential_status"] == "rejected"
    assert "decision_reason" not in public
    assert "evidence" not in public


def test_a_decided_kind_can_be_resubmitted_and_only_one_claim_stays_pending(client):
    login(client, "mentor-hao")
    first = submit_ok(client)

    login(client, "admin-demo")
    assert (
        decide(client, first["id"], "rejected", "Evidence is unreadable.").status_code
        == 200
    )

    login(client, "mentor-hao")
    second = submit_ok(client)  # spec 005: a decided kind may be resubmitted
    assert second["id"] != first["id"]
    assert second["status"] == "pending"

    duplicate = submit(client, "degree")
    assert duplicate.status_code == 409
    assert duplicate.json()["detail"]["code"] == "credential_pending"

    own = client.get("/api/mentors/me/credentials").json()
    statuses = [item["status"] for item in own["items"]]
    assert statuses.count("pending") == 1
    assert statuses.count("rejected") == 1
    assert own["credential_status"] == "pending"
