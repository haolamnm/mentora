"""Authentication Repository: identity SQL on the caller's connection."""

from uuid import uuid4


class AuthRepository:
    def __init__(self, conn):
        self.conn = conn

    def prune(self) -> None:
        """Drop spent rows; called on sign-in start so tables stay small."""
        self.conn.execute(
            "DELETE FROM oauth_states WHERE expires_at < now() - interval '1 day'"
        )
        self.conn.execute(
            "DELETE FROM signup_tickets WHERE expires_at < now() - interval '1 day'"
        )
        self.conn.execute("DELETE FROM sessions WHERE expires_at < now()")

    def create_state(
        self, token_hash: str, minutes: int = 10, discovery_query: str | None = None
    ) -> None:
        self.conn.execute(
            "INSERT INTO oauth_states(token_hash,expires_at,discovery_query) VALUES (%s,now()+make_interval(mins=>%s),%s)",
            (token_hash, minutes, discovery_query),
        )

    def consume_state(self, token_hash: str):
        """Single use: mark the state spent and return it only once."""
        return self.conn.execute(
            """UPDATE oauth_states SET used_at=now()
            WHERE token_hash=%s AND used_at IS NULL AND expires_at>now()
            RETURNING token_hash, discovery_query""",
            (token_hash,),
        ).fetchone()

    def identity(self, provider: str, subject: str):
        return self.conn.execute(
            """SELECT i.provider,i.subject,i.email AS identity_email,u.*
            FROM identities i JOIN users u ON u.id=i.user_id
            WHERE i.provider=%s AND i.subject=%s""",
            (provider, subject),
        ).fetchone()

    def user_by_email(self, email: str):
        return self.conn.execute(
            "SELECT * FROM users WHERE email IS NOT NULL AND lower(email)=lower(%s)",
            (email,),
        ).fetchone()

    def user(self, user_id: str):
        return self.conn.execute(
            "SELECT * FROM users WHERE id=%s", (user_id,)
        ).fetchone()

    def user_by_auth_id(self, auth_user_id: str):
        return self.conn.execute(
            "SELECT * FROM users WHERE auth_user_id=%s", (auth_user_id,)
        ).fetchone()

    def link_auth_user(self, user_id: str, auth_user_id: str):
        self.conn.execute(
            """UPDATE users
            SET auth_user_id=%s, onboarded_at=coalesce(onboarded_at, now())
            WHERE id=%s""",
            (auth_user_id, user_id),
        )

    def identities_for_user(self, provider: str, user_id: str):
        return self.conn.execute(
            "SELECT subject FROM identities WHERE provider=%s AND user_id=%s",
            (provider, user_id),
        ).fetchall()

    def link_identity(self, provider: str, subject: str, user_id: str, email: str):
        self.conn.execute(
            """INSERT INTO identities(provider,subject,user_id,email) VALUES (%s,%s,%s,%s)
            ON CONFLICT(provider,subject) DO NOTHING""",
            (provider, subject, user_id, email),
        )

    def create_ticket(
        self,
        token_hash: str,
        provider: str,
        subject: str,
        email: str,
        display_name: str,
        minutes: int = 15,
    ) -> None:
        self.conn.execute(
            """INSERT INTO signup_tickets(token_hash,provider,subject,email,display_name,expires_at)
            VALUES (%s,%s,%s,%s,%s,now()+make_interval(mins=>%s))""",
            (token_hash, provider, subject, email, display_name, minutes),
        )

    def consume_ticket(self, token_hash: str):
        return self.conn.execute(
            """UPDATE signup_tickets SET used_at=now()
            WHERE token_hash=%s AND used_at IS NULL AND expires_at>now()
            RETURNING provider,subject,email,display_name""",
            (token_hash,),
        ).fetchone()

    def create_user(self, name: str, role: str, email: str):
        """Insert an onboarded user. The role is chosen server-side; never 'admin'."""
        return self.conn.execute(
            """INSERT INTO users(id,name,role,email,onboarded_at) VALUES (%s,%s,%s,%s,now())
            RETURNING id,name,role,email,onboarded_at""",
            (f"u-{uuid4().hex[:12]}", name, role, email),
        ).fetchone()

    def create_user_with_id(self, user_id: str, name: str, role: str, email: str):
        """Insert an onboarded user whose id is the Supabase Auth subject."""
        return self.conn.execute(
            """INSERT INTO users(id,name,role,email,onboarded_at,auth_user_id)
            VALUES (%s,%s,%s,%s,now(),%s)
            RETURNING id,name,role,email,onboarded_at,auth_user_id""",
            (user_id, name, role, email, user_id),
        ).fetchone()

    def open_session(self, token_hash: str, user_id: str, hours: int) -> None:
        self.conn.execute(
            "INSERT INTO sessions(token_hash,user_id,expires_at) VALUES (%s,%s,now()+make_interval(hours=>%s))",
            (token_hash, user_id, hours),
        )

    def close_session(self, token_hash: str) -> None:
        self.conn.execute("DELETE FROM sessions WHERE token_hash=%s", (token_hash,))
