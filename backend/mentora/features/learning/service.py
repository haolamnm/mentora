"""Service Layer of the learning package: one object, one module per functional group.

``profiles.py`` (FG1, FG2), ``rooms.py`` (FG4, FG5) and ``revisions.py`` (FG5, FG6)
share the transaction and the room authorization in ``base.py``.
"""

from mentora.features.learning.profiles import ProfileService
from mentora.features.learning.revisions import RevisionService
from mentora.features.learning.rooms import RoomService


class LearningService(ProfileService, RoomService, RevisionService):
    """Used by the learning routes and created once in ``main.py``."""
