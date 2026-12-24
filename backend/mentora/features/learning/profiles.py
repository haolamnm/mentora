"""FG1 and FG2: mentor search, teaching profiles and credential claims."""

from mentora.core.errors import fail
from mentora.features.learning.base import LearningBase
from mentora.features.learning.repository import LearningRepository


class ProfileService(LearningBase):
    def discover(self, user, course, subject, level, goal, limit, offset):
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            rows = repo.mentors(course.casefold(), subject.casefold(), level)
            ranked = [self.strategy.rank(row, course, goal) for row in rows]
            ranked.sort(key=lambda row: (-row["match"]["score"], row["user_id"]))
            page = [row["user_id"] for row in ranked[offset : offset + limit]]
            cards = repo.mentor_cards(page)
        return {
            "items": [
                self.strategy.rank(cards[mentor_id], course, goal)
                for mentor_id in page
                if mentor_id in cards
            ],
            "total": len(ranked),
            "limit": limit,
            "offset": offset,
            "strategy": self.strategy.name,
        }

    def profile(self, user, body):
        if user["role"] != "mentor":
            fail(403, "mentor_required", "Only mentors can publish a teaching profile.")
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            saved = repo.save_profile(user["id"], body)
            return {**saved, "credential_status": repo.credential_status(user["id"])}

    def my_profile(self, user):
        """Owner read: unpublished fields included, because this is the editor."""
        if user["role"] != "mentor":
            fail(403, "mentor_required", "Only mentors have a teaching profile.")
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            saved = repo.owner_profile(user["id"]) or {
                "user_id": user["id"],
                "bio": "",
                "courses": [],
                "subjects": [],
                "school_level": "",
                "published": False,
                "teaching_scope": [],
                "out_of_scope": [],
                "headline": "",
                "experience": "",
                "languages": [],
            }
            return {**saved, "credential_status": repo.credential_status(user["id"])}

    def submit_credential(self, user, body):
        """A mentor submits evidence; the decision stays with an administrator."""
        if user["role"] != "mentor":
            fail(403, "mentor_required", "Only mentors can submit credentials.")
        with self.transaction(user) as conn:
            saved = LearningRepository(conn).submit_credential(user["id"], body)
        if not saved:
            fail(
                409,
                "credential_pending",
                "That credential type is already awaiting review.",
            )
        return saved

    def my_credentials(self, user):
        if user["role"] != "mentor":
            fail(403, "mentor_required", "Only mentors have submitted credentials.")
        with self.transaction(user) as conn:
            repo = LearningRepository(conn)
            items = repo.credentials(user["id"])
            status = repo.credential_status(user["id"])
        return {"items": items, "credential_status": status}

    def public_profile(self, mentor_id, user):
        """Public-safe read: published only, and only the declared public fields."""
        with self.transaction(user) as conn:
            profile = LearningRepository(conn).public_profile(mentor_id)
        if not profile:
            fail(404, "mentor_not_found", "Mentor profile not found.")
        # A profile read has no search query; ranking still supplies the neutral
        # match envelope and the strategy's real maximum points.
        return self.strategy.rank(profile, "", "")
