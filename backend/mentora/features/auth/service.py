"""Service Layer: sign-in, onboarding, session issue and logout.

Identity, role and onboarding state are decided here from the provider response,
never from the request body.
"""

import secrets

from psycopg.errors import UniqueViolation

from mentora.core.config import settings
from mentora.core.db import db
from mentora.core.errors import fail
from mentora.core.security import SUSPENDED, hash_token
from mentora.features.auth import provider as identity_provider
from mentora.features.auth.demo import ACCOUNTS
from mentora.features.auth.repository import AuthRepository

ALLOWED_ROLES = ("learner", "mentor")


class AuthService:
    def __init__(self, db_factory=None, provider_factory=None):
        self.db = db_factory or db
        self.provider_factory = (
            provider_factory or identity_provider.configured_provider
        )

    @staticmethod
    def public_user(user) -> dict:
        return {
            "id": user["id"],
            "name": user["name"],
            "role": user["role"],
            "email": user["email"],
            "onboarded": bool(user["onboarded_at"]),
            "status": "active" if user["onboarded_at"] else "pending",
        }

    def _issue_session(self, repo, user) -> str:
        if user.get("suspended_at"):
            fail(403, "suspended", SUSPENDED)
        token = secrets.token_urlsafe(32)
        repo.open_session(hash_token(token), user["id"], settings.session_hours)
        return token

    def providers(self) -> dict:
        return {
            "google": self.provider_factory().configured,
            "demo": settings.demo_auth,
        }

    def start(self, discovery_query: str | None = None) -> str:
        """Create a single-use CSRF state and return the provider authorize URL."""
        provider = self.provider_factory()
        if not provider.configured:
            fail(
                503,
                "provider_not_configured",
                "Google sign-in is not configured on this server.",
            )
        state = secrets.token_urlsafe(32)
        with self.db() as conn:
            repo = AuthRepository(conn)
            repo.prune()
            repo.create_state(hash_token(state), discovery_query=discovery_query)
        return provider.authorize_url(state)

    def _exchange(self, provider, code: str):
        """Keep provider failures uniform: no raw provider error reaches a client."""
        try:
            return provider.exchange(code)
        except identity_provider.ProviderError as ex:
            fail(ex.status, ex.code, "Signing in with Google failed. Try again.")

    def callback(self, code: str, state: str) -> dict:
        """Validate the state, verify the code with the provider, then resume."""
        provider = self.provider_factory()
        if not provider.configured:
            fail(
                503,
                "provider_not_configured",
                "Google sign-in is not configured on this server.",
            )
        with self.db() as conn:
            spent = AuthRepository(conn).consume_state(hash_token(state))
        if not spent:
            fail(
                401,
                "invalid_state",
                "This sign-in attempt expired or was already used. Start again.",
            )
        identity = self._exchange(provider, code)
        with self.db() as conn:
            repo = AuthRepository(conn)
            known = repo.identity(provider.name, identity.subject)
            if known:
                return {
                    "kind": "session",
                    "discovery_query": spent["discovery_query"],
                    "token": self._issue_session(repo, known),
                    "user": self.public_user(known),
                }
            # Same verified email can belong to an account provisioned without
            # Google (for example a seeded administrator). One Google identity per
            # account stays the rule, so a recycled email cannot take it over.
            existing = (
                repo.user_by_email(identity.email) if identity.email_verified else None
            )
            if existing:
                if repo.identities_for_user(provider.name, existing["id"]):
                    fail(
                        409,
                        "account_exists",
                        "This email already has an account. Sign in with the Google account you used before.",
                    )
                repo.link_identity(
                    provider.name, identity.subject, existing["id"], identity.email
                )
                return {
                    "kind": "session",
                    "discovery_query": spent["discovery_query"],
                    "token": self._issue_session(repo, existing),
                    "user": self.public_user(existing),
                }
            ticket = secrets.token_urlsafe(32)
            repo.create_ticket(
                hash_token(ticket),
                provider.name,
                identity.subject,
                identity.email,
                identity.name,
            )
            return {
                "kind": "onboarding",
                "discovery_query": spent["discovery_query"],
                "ticket": ticket,
                "email": identity.email,
                "display_name": identity.name,
            }

    def onboard(self, ticket: str, role: str, display_name: str | None = None) -> dict:
        if role not in ALLOWED_ROLES:
            fail(403, "role_not_allowed", "Choose learner or mentor to continue.")
        with self.db() as conn:
            repo = AuthRepository(conn)
            claim = repo.consume_ticket(hash_token(ticket))
            if not claim:
                fail(
                    409,
                    "ticket_invalid",
                    "This sign-up expired or was already used. Sign in again.",
                )
            try:
                user = repo.create_user(
                    display_name or claim["display_name"], role, claim["email"]
                )
                repo.link_identity(
                    claim["provider"], claim["subject"], user["id"], claim["email"]
                )
            except UniqueViolation:
                fail(
                    409,
                    "account_exists",
                    "This account is already set up. Sign in again.",
                )
            return {
                "token": self._issue_session(repo, user),
                "user": self.public_user(user),
            }

    def onboard_supabase(self, identity: dict, role: str, display_name: str | None):
        """Create the app user for a Supabase-verified identity."""
        if role not in ALLOWED_ROLES:
            fail(403, "role_not_allowed", "Choose learner or mentor to continue.")
        name = (display_name or identity["name"]).strip()[:80] or "New user"
        with self.db() as conn:
            repo = AuthRepository(conn)
            if repo.user_by_auth_id(identity["id"]):
                fail(409, "already_onboarded", "This account is already set up.")
            if identity["email"]:
                existing = repo.user_by_email(identity["email"])
                if existing:
                    if (
                        existing["auth_user_id"]
                        and existing["auth_user_id"] != identity["id"]
                    ):
                        fail(
                            409,
                            "account_exists",
                            "This email is already linked to another sign-in.",
                        )
                    repo.link_auth_user(existing["id"], identity["id"])
                    linked = repo.user_by_auth_id(identity["id"])
                    return {"user": self.public_user(linked)}
            try:
                user = repo.create_user_with_id(
                    identity["id"], name, role, identity["email"] or None
                )
            except UniqueViolation:
                fail(
                    409,
                    "account_exists",
                    "This email already has an account. Sign in again.",
                )
        return {"user": self.public_user(user)}

    def demo_login(self, user_id: str) -> str:
        """Issue a session for one server-owned synthetic account."""
        if not settings.demo_auth or user_id not in {a[0] for a in ACCOUNTS}:
            fail(
                403,
                "demo_disabled",
                "Demo authentication is disabled or account is invalid.",
            )
        with self.db() as conn:
            repo = AuthRepository(conn)
            repo.prune()
            return self._issue_session(repo, repo.user(user_id))

    def logout(self, token: str | None) -> None:
        if not token:
            return
        with self.db() as conn:
            AuthRepository(conn).close_session(hash_token(token))
