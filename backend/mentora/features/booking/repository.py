"""Repository: booking SQL on the caller's connection. Never commits or authorizes."""


class BookingRepository:
    def __init__(self, conn):
        self.conn = conn

    def slots_for(self, user_id, role: str = "mentor"):
        gate = (
            """AND (
                EXISTS (
                    SELECT 1 FROM connections c
                    WHERE c.learner_id=%s AND c.mentor_id=s.mentor_id AND c.status='accepted'
                )
                OR (s.held_by=%s AND s.held_until>now())
            )"""
            if role == "learner"
            else ""
        )
        params = (
            (user_id, user_id, user_id, user_id)
            if role == "learner"
            else (user_id, user_id)
        )
        return self.conn.execute(
            f"""SELECT s.id, s.mentor_id, u.name AS mentor_name, s.starts_at, s.ends_at,
            CASE WHEN EXISTS(SELECT 1 FROM bookings b WHERE b.slot_id=s.id AND b.status='confirmed') THEN 'booked'
            WHEN s.held_until>now() AND s.held_by=%s THEN 'held_by_you'
            WHEN s.held_until>now() THEN 'held' ELSE 'available' END AS state,
            CASE WHEN s.held_by=%s AND s.held_until>now() THEN s.held_until ELSE NULL END AS held_until
            FROM slots s JOIN users u ON u.id=s.mentor_id WHERE s.starts_at>now()
            AND NOT account_suspended(s.mentor_id) {gate} ORDER BY s.starts_at""",
            params,
        ).fetchall()

    def add_slot(self, slot_id, mentor_id, starts_at, ends_at):
        self.conn.execute(
            "INSERT INTO slots(id,mentor_id,starts_at,ends_at) VALUES (%s,%s,%s,%s)",
            (slot_id, mentor_id, starts_at, ends_at),
        )

    def lock_slot(self, slot_id):
        """Row-lock a slot and return it with database time as ``db_now``."""
        return self.conn.execute(
            "SELECT *, now() AS db_now FROM slots WHERE id=%s FOR UPDATE", (slot_id,)
        ).fetchone()

    def is_booked(self, slot_id):
        return bool(
            self.conn.execute(
                "SELECT 1 FROM bookings WHERE slot_id=%s AND status='confirmed'",
                (slot_id,),
            ).fetchone()
        )

    def lock_learner(self, learner_id):
        """One confirmation at a time per learner, so two mentors cannot be booked at once."""
        self.conn.execute(
            "SELECT pg_advisory_xact_lock(hashtext('learner-bookings'), hashtext(%s))",
            (learner_id,),
        )

    def learner_is_busy(self, learner_id, starts_at, ends_at):
        """A confirmed, unfinished session of this learner overlaps the given time."""
        return bool(
            self.conn.execute(
                """SELECT 1 FROM bookings b JOIN slots s ON s.id=b.slot_id
                WHERE b.learner_id=%s AND b.status='confirmed'
                  AND s.starts_at<%s AND s.ends_at>%s
                  AND NOT EXISTS (SELECT 1 FROM workspaces w
                    WHERE w.booking_id=b.id AND w.completed_at IS NOT NULL)""",
                (learner_id, ends_at, starts_at),
            ).fetchone()
        )

    def hold(self, slot_id, user_id):
        return self.conn.execute(
            "UPDATE slots SET held_by=%s, held_until=now()+interval '10 minutes' WHERE id=%s RETURNING held_until",
            (user_id, slot_id),
        ).fetchone()

    def release_hold(self, slot_id):
        self.conn.execute(
            "UPDATE slots SET held_by=NULL, held_until=NULL WHERE id=%s", (slot_id,)
        )

    def insert_booking(self, booking_id, slot_id, learner_id, mentor_id, topic, notes):
        self.conn.execute(
            "INSERT INTO bookings(id,slot_id,learner_id,mentor_id,topic,notes) VALUES (%s,%s,%s,%s,%s,%s)",
            (booking_id, slot_id, learner_id, mentor_id, topic, notes),
        )

    def visible_bookings(self):
        """Bookings visible to the current RLS identity."""
        return self.conn.execute(
            """SELECT b.*, s.starts_at, s.ends_at, u.name AS mentor_name, l.name AS learner_name,
            EXISTS(SELECT 1 FROM workspaces w WHERE w.booking_id=b.id AND w.completed_at IS NOT NULL)
              AS completed
            FROM bookings b JOIN slots s ON s.id=b.slot_id JOIN users u ON u.id=b.mentor_id
            JOIN users l ON l.id=b.learner_id ORDER BY s.starts_at, b.created_at"""
        ).fetchall()

    def booking(self, booking_id):
        return self.conn.execute(
            "SELECT * FROM bookings WHERE id=%s", (booking_id,)
        ).fetchone()

    def lock_booking(self, booking_id):
        self.conn.execute(
            "SELECT id FROM bookings WHERE id=%s FOR UPDATE", (booking_id,)
        )

    def workspace_completed(self, booking_id):
        # Read across features: a completed learning workspace freezes its booking.
        return bool(
            self.conn.execute(
                "SELECT 1 FROM workspaces WHERE booking_id=%s AND completed_at IS NOT NULL",
                (booking_id,),
            ).fetchone()
        )

    def cancel(self, booking_id, learner_id):
        self.conn.execute(
            "UPDATE bookings SET status='cancelled' WHERE id=%s AND learner_id=%s",
            (booking_id, learner_id),
        )

    def confirmed_schedule(self, booking_id):
        return self.conn.execute(
            """SELECT b.id,s.starts_at,s.ends_at FROM bookings b JOIN slots s ON s.id=b.slot_id
            WHERE b.id=%s AND b.status='confirmed'""",
            (booking_id,),
        ).fetchone()
