"""Administrator Repository: credential queue and decision SQL."""


class AdminRepository:
    def __init__(self, conn):
        self.conn = conn

    def queue(self, status: str = "pending"):
        return self.conn.execute(
            """SELECT c.id,c.mentor_id,m.name AS mentor_name,m.email AS mentor_email,
              c.kind,c.evidence,c.status,c.submitted_at,
              coalesce(s.credential_status,'unverified') AS credential_status
            FROM credentials c
            JOIN mentor_contact m ON m.mentor_id=c.mentor_id
            LEFT JOIN mentor_credential_status s ON s.mentor_id=c.mentor_id
            WHERE (%s='' OR c.status=%s)
            ORDER BY c.submitted_at, c.id""",
            (status, status),
        ).fetchall()

    def credential(self, credential_id):
        return self.conn.execute(
            "SELECT * FROM credentials WHERE id=%s", (credential_id,)
        ).fetchone()

    def decide(self, credential_id, outcome: str, reviewer: str, reason: str):
        """Only a pending credential moves; a decided one returns no row."""
        return self.conn.execute(
            """UPDATE credentials SET status=%s,reviewed_by=%s,reviewed_at=now(),decision_reason=%s
            WHERE id=%s AND status='pending'
            RETURNING id,mentor_id,status,reviewed_by,reviewed_at,decision_reason""",
            (outcome, reviewer, reason, credential_id),
        ).fetchone()

    def audit(self, credential_id, mentor_id, decided_by, outcome, reason):
        return self.conn.execute(
            """INSERT INTO credential_decisions(credential_id,mentor_id,decided_by,outcome,reason)
            VALUES (%s,%s,%s,%s,%s) RETURNING decided_at""",
            (credential_id, mentor_id, decided_by, outcome, reason),
        ).fetchone()

    def credential_status(self, mentor_id: str) -> str:
        row = self.conn.execute(
            "SELECT credential_status FROM mentor_credential_status WHERE mentor_id=%s",
            (mentor_id,),
        ).fetchone()
        return row["credential_status"] if row else "unverified"

    def accounts(self, query: str, status: str):
        return self.conn.execute(
            """SELECT u.id,u.name,u.email,u.role,
              CASE WHEN u.suspended_at IS NULL THEN 'active' ELSE 'suspended' END AS status,
              a.action AS last_action,a.reason AS last_reason,a.decided_at AS last_decided_at
            FROM users u LEFT JOIN LATERAL (
              SELECT action,reason,decided_at FROM account_actions
              WHERE user_id=u.id ORDER BY decided_at DESC LIMIT 1) a ON true
            WHERE (%(q)s='' OR strpos(lower(u.name),lower(%(q)s))>0
                   OR strpos(lower(coalesce(u.email,'')),lower(%(q)s))>0)
              AND (%(status)s='' OR (u.suspended_at IS NOT NULL)=(%(status)s='suspended'))
            ORDER BY lower(u.name),u.id LIMIT 100""",
            {"q": query, "status": status},
        ).fetchall()

    def lock_future_slots(self, user_id: str) -> None:
        self.conn.execute(
            """SELECT s.id FROM slots s WHERE s.starts_at>now()
              AND (s.mentor_id=%(id)s OR s.held_by=%(id)s OR EXISTS(
                SELECT 1 FROM bookings b WHERE b.slot_id=s.id AND b.learner_id=%(id)s))
            ORDER BY s.id FOR UPDATE""",
            {"id": user_id},
        )

    def lock_account(self, user_id: str):
        return self.conn.execute(
            """SELECT id,role,suspended_at,
              CASE WHEN suspended_at IS NULL THEN 'active' ELSE 'suspended' END AS status
            FROM users WHERE id=%s FOR UPDATE""",
            (user_id,),
        ).fetchone()

    def mark_suspended(self, user_id: str, suspended: bool) -> None:
        self.conn.execute(
            "UPDATE users SET suspended_at=CASE WHEN %s THEN now() END WHERE id=%s",
            (suspended, user_id),
        )

    def cancel_future_bookings(self, user_id: str) -> int:
        """Release the account's holds and cancel its sessions that have not begun."""
        self.conn.execute(
            """UPDATE slots SET held_by=NULL,held_until=NULL
            WHERE held_until>now() AND (held_by=%s OR mentor_id=%s)""",
            (user_id, user_id),
        )
        return self.conn.execute(
            """UPDATE bookings b SET status='cancelled' FROM slots s
            WHERE s.id=b.slot_id AND s.starts_at>now() AND b.status='confirmed'
              AND (b.learner_id=%s OR b.mentor_id=%s)
              AND NOT EXISTS (SELECT 1 FROM workspaces w
                WHERE w.booking_id=b.id AND w.completed_at IS NOT NULL)""",
            (user_id, user_id),
        ).rowcount

    def audit_account(self, user_id, decided_by, action, reason) -> None:
        self.conn.execute(
            """INSERT INTO account_actions(user_id,decided_by,action,reason)
            VALUES (%s,%s,%s,%s)""",
            (user_id, decided_by, action, reason),
        )
