"""Review queries on the caller's transaction. Never commits or authorizes."""


class ReviewRepository:
    def __init__(self, conn):
        self.conn = conn

    def booking_for_review(self, booking_id):
        return self.conn.execute(
            """SELECT b.*, w.completed_at FROM bookings b
            LEFT JOIN workspaces w ON w.booking_id=b.id
            WHERE b.id=%s FOR UPDATE OF b""",
            (booking_id,),
        ).fetchone()

    def existing(self, booking_id):
        return self.conn.execute(
            "SELECT * FROM reviews WHERE booking_id=%s", (booking_id,)
        ).fetchone()

    def insert(self, review_id, booking, body):
        return self.conn.execute(
            """INSERT INTO reviews(id,booking_id,learner_id,mentor_id,clarity_rating,
            patience_rating,punctuality_rating,comment)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING *""",
            (
                review_id,
                booking["id"],
                booking["learner_id"],
                booking["mentor_id"],
                body.clarity_rating,
                body.patience_rating,
                body.punctuality_rating,
                body.comment,
            ),
        ).fetchone()

    def eligible(self, learner_id):
        return self.conn.execute(
            """SELECT b.id AS booking_id, b.mentor_id, b.topic, u.name AS mentor_name,
            s.starts_at, s.ends_at
            FROM bookings b
            JOIN slots s ON s.id=b.slot_id
            JOIN users u ON u.id=b.mentor_id
            JOIN workspaces w ON w.booking_id=b.id AND w.completed_at IS NOT NULL
            LEFT JOIN reviews r ON r.booking_id=b.id
            WHERE b.learner_id=%s AND b.status='confirmed' AND r.id IS NULL
            ORDER BY s.starts_at""",
            (learner_id,),
        ).fetchall()

    def reputation(self, mentor_id):
        return self.conn.execute(
            "SELECT mentor_reputation(%s) AS value", (mentor_id,)
        ).fetchone()["value"]
