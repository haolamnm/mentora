"""Process configuration read once from the environment.

``settings`` is a mutable singleton so tests can toggle values (for example
``settings.demo_auth``) without re-importing modules.
"""

import os
from dataclasses import dataclass


@dataclass
class Settings:
    database_url: str
    demo_auth: bool
    allowed_origin: str


def load() -> Settings:
    return Settings(
        database_url=os.getenv(
            "DATABASE_URL", "postgresql://postgres@127.0.0.1:55440/mentora_s4"
        ),
        demo_auth=os.getenv("MENTORA_DEMO_AUTH", "0") == "1",
        allowed_origin=os.getenv("MENTORA_ORIGIN", "http://127.0.0.1:3039"),
    )


settings = load()
