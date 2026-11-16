"""Browser-side seed for spec 005 sample connections.

Until /api/connections exists, accepted learner–mentor connections live in the
browser's localStorage (frontend/src/lib/connection-api.ts). Booking checks that are
not about connecting call this so their learners can see the mentor's open times.
When the server API lands, replace this with an API or database seed.
"""

import json

from playwright.sync_api import BrowserContext

KEY = "mentora:sample-connections"
NAMES = {
    "learner-tri": "Anh Tri (demo)",
    "learner-minh": "Minh Tran (demo)",
    "mentor-hao": "Hao Lam (demo)",
}


def accept_connections(context: BrowserContext, pairs: list[tuple[str, str]]) -> None:
    """Add accepted (learner, mentor) connections on every page load if missing."""
    items = [
        {
            "id": f"seed-{learner}-{mentor}",
            "learner": {"id": learner, "name": NAMES[learner], "avatar_url": None},
            "mentor": {"id": mentor, "name": NAMES[mentor], "avatar_url": None},
            "status": "accepted",
            "message": "",
            "course": "",
            "created_at": "2026-11-16T00:00:00.000Z",
            "responded_at": "2026-11-16T00:00:00.000Z",
        }
        for learner, mentor in pairs
    ]
    context.add_init_script(
        f"""(() => {{ try {{
          const key = {json.dumps(KEY)}, seed = {json.dumps(items)};
          const all = JSON.parse(localStorage.getItem(key) || "[]");
          for (const c of seed) if (!all.some(a => a.learner.id === c.learner.id && a.mentor.id === c.mentor.id)) all.push(c);
          localStorage.setItem(key, JSON.stringify(all));
        }} catch (e) {{}} }})();"""
    )
