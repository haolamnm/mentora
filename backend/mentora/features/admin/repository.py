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
