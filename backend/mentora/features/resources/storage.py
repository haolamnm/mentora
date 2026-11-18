"""Local filesystem adapter for course-resource bytes (FG9 / UC-07).

This module owns only storage and upload validation. The service will own
authorization, metadata and audit history once S4-27 (SCRUM-79) adds the
``resources`` table; keeping the adapter separate means that half is testable now
and the storage can later be replaced by object storage without touching routes.

Security rules enforced here:

* only PDF files, detected by extension, declared type and the ``%PDF-`` header;
* at most 50 MB (UC-07);
* the client's filename is metadata only. Stored keys are generated, so a path
  traversal or a Windows drive/ADS name can never become a filesystem path.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

PDF_MAGIC = b"%PDF-"
PDF_MIME = "application/pdf"
MAX_BYTES = 50 * 1024 * 1024
_KEY = re.compile(r"[0-9a-f]{32}\.pdf")


class ResourceRejected(ValueError):
    """Client-visible upload rejection; the service maps it to a 4xx error."""


class ResourceNotFound(LookupError):
    """The stored object does not exist (deleted or never written)."""


@dataclass(frozen=True)
class StoredResource:
    key: str
    filename: str
    content_type: str
    size_bytes: int


class LocalResourceStorage:
    """Store resources under one directory, keyed by opaque generated names."""

    def __init__(self, root: Path, max_bytes: int = MAX_BYTES):
        self.root = Path(root).resolve()
        self.max_bytes = max_bytes
        # No filesystem work here: the app builds this at import, and a read-only
        # host (Vercel) would crash every route, not just uploads.

    def save(self, filename: str, content: bytes, content_type: str) -> StoredResource:
        name = self._client_filename(filename)
        media_type = content_type.split(";", 1)[0].strip().lower()
        if media_type != PDF_MIME:
            raise ResourceRejected("Only PDF files are accepted.")
        if not content:
            raise ResourceRejected("The file is empty.")
        if PDF_MAGIC not in content[:1024]:
            raise ResourceRejected("The file is not a PDF.")
        if len(content) > self.max_bytes:
            limit = self.max_bytes // (1024 * 1024)
            raise ResourceRejected(f"The file exceeds {limit} MB.")

        key = f"{uuid4().hex}.pdf"
        self.root.mkdir(parents=True, exist_ok=True)
        (self.root / key).write_bytes(content)
        return StoredResource(
            key=key,
            filename=name,
            content_type=PDF_MIME,
            size_bytes=len(content),
        )

    def read(self, key: str) -> bytes:
        try:
            return self._path(key).read_bytes()
        except FileNotFoundError as exc:
            raise ResourceNotFound("Resource not found.") from exc

    def delete(self, key: str) -> None:
        """Remove the object; deleting an already-missing valid key is a no-op."""
        try:
            self._path(key).unlink()
        except FileNotFoundError:
            return

    def _path(self, key: str) -> Path:
        if not _KEY.fullmatch(key):
            raise ResourceNotFound("Resource not found.")
        path = (self.root / key).resolve()
        if path.parent != self.root:
            raise ResourceNotFound("Resource not found.")
        return path

    @staticmethod
    def _client_filename(filename: str) -> str:
        name = filename.strip()
        if (
            not name
            or name != filename
            or name in {".", ".."}
            or Path(name).name != name
            or any(char in name for char in ("/", "\\", ":", "\x00"))
        ):
            raise ResourceRejected("Use a plain file name.")
        if Path(name).suffix.lower() != ".pdf":
            raise ResourceRejected("Only PDF files are accepted.")
        return name
