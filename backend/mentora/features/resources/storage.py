"""Storage adapters for course-resource bytes (FG9 / UC-07).

Provides two implementations of the storage adapter:
1. ``LocalResourceStorage``: Local filesystem for development and offline tests.
2. ``SupabaseResourceStorage``: Supabase Storage REST API for persistent cloud deployments.

Security rules enforced across all adapters:
* only PDF files, detected by extension, declared type and the ``%PDF-`` header;
* at most 50 MB (UC-07);
* the client's filename is metadata only. Stored keys are generated UUIDs, so a
  path traversal or a Windows drive/ADS name can never escape the storage boundary.
"""

from __future__ import annotations

import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol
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


def validate_client_filename(filename: str) -> str:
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


def validate_pdf_content(
    filename: str, content: bytes, content_type: str, max_bytes: int = MAX_BYTES
) -> str:
    name = validate_client_filename(filename)
    media_type = content_type.split(";", 1)[0].strip().lower()
    if media_type != PDF_MIME:
        raise ResourceRejected("Only PDF files are accepted.")
    if not content:
        raise ResourceRejected("The file is empty.")
    if PDF_MAGIC not in content[:1024]:
        raise ResourceRejected("The file is not a PDF.")
    if len(content) > max_bytes:
        limit = max_bytes // (1024 * 1024)
        raise ResourceRejected(f"The file exceeds {limit} MB.")
    return name


class ResourceStorage(Protocol):
    def save(
        self, filename: str, content: bytes, content_type: str
    ) -> StoredResource: ...
    def read(self, key: str) -> bytes: ...
    def delete(self, key: str) -> None: ...


class LocalResourceStorage:
    """Store resources under one directory, keyed by opaque generated names."""

    def __init__(self, root: Path, max_bytes: int = MAX_BYTES):
        self.root = Path(root).resolve()
        self.max_bytes = max_bytes

    def save(self, filename: str, content: bytes, content_type: str) -> StoredResource:
        name = validate_pdf_content(filename, content, content_type, self.max_bytes)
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
        return validate_client_filename(filename)


class SupabaseResourceStorage:
    """Store resources in a Supabase Storage bucket via REST API (FG9 / UC-07)."""

    def __init__(
        self,
        url: str,
        key: str,
        bucket: str = "course-resources",
        max_bytes: int = MAX_BYTES,
    ):
        self.url = url.rstrip("/")
        self.key = key
        self.bucket = bucket.strip("/")
        self.max_bytes = max_bytes

    def _headers(self, content_type: str | None = None) -> dict[str, str]:
        headers: dict[str, str] = {
            "apikey": self.key,
        }
        # New sb_secret_... keys are not JWTs and must only be sent via apikey header.
        if self.key.startswith("eyJ"):
            headers["Authorization"] = f"Bearer {self.key}"
        if content_type:
            headers["Content-Type"] = content_type
        return headers

    def save(self, filename: str, content: bytes, content_type: str) -> StoredResource:
        name = validate_pdf_content(filename, content, content_type, self.max_bytes)
        key = f"{uuid4().hex}.pdf"
        endpoint = f"{self.url}/storage/v1/object/{self.bucket}/{key}"

        headers = self._headers(PDF_MIME)
        headers["x-upsert"] = "true"

        req = urllib.request.Request(
            endpoint,
            data=content,
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                if resp.status not in (200, 201):
                    raise RuntimeError(
                        f"Supabase Storage returned status {resp.status}"
                    )
        except urllib.error.HTTPError as exc:
            if exc.code in (400, 422):
                msg = exc.read().decode("utf-8", errors="replace")
                raise ResourceRejected(f"Supabase upload rejected: {msg}") from exc
            raise RuntimeError(f"Supabase Storage upload failed: {exc}") from exc
        except Exception as exc:
            raise RuntimeError(f"Supabase Storage network error: {exc}") from exc

        return StoredResource(
            key=key,
            filename=name,
            content_type=PDF_MIME,
            size_bytes=len(content),
        )

    def read(self, key: str) -> bytes:
        if not _KEY.fullmatch(key):
            raise ResourceNotFound("Resource not found.")

        # Try authenticated endpoint first, fallback to public object endpoint
        endpoint = f"{self.url}/storage/v1/object/authenticated/{self.bucket}/{key}"
        req = urllib.request.Request(endpoint, headers=self._headers(), method="GET")

        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code in (400, 404):
                # Try public endpoint in case the bucket is configured as public
                pub_endpoint = (
                    f"{self.url}/storage/v1/object/public/{self.bucket}/{key}"
                )
                pub_req = urllib.request.Request(
                    pub_endpoint, headers=self._headers(), method="GET"
                )
                try:
                    with urllib.request.urlopen(pub_req, timeout=30) as pub_resp:
                        return pub_resp.read()
                except Exception:
                    raise ResourceNotFound("Resource not found.") from exc
            raise ResourceNotFound("Resource not found.") from exc
        except Exception as exc:
            raise ResourceNotFound("Resource not found.") from exc

    def delete(self, key: str) -> None:
        """Remove the object from the bucket; deleting missing object is safe."""
        if not _KEY.fullmatch(key):
            raise ResourceNotFound("Resource not found.")

        endpoint = f"{self.url}/storage/v1/object/{self.bucket}/{key}"
        req = urllib.request.Request(endpoint, headers=self._headers(), method="DELETE")
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                _ = resp.read()
        except urllib.error.HTTPError as exc:
            if exc.code in (404, 400):
                return
            raise RuntimeError(f"Supabase Storage delete failed: {exc}") from exc
        except Exception:
            return


def build_storage(settings) -> ResourceStorage:
    """Factory selecting the storage adapter based on environment configuration."""
    if getattr(settings, "use_supabase_storage", False) and getattr(
        settings, "supabase_url", ""
    ):
        auth_key = getattr(settings, "supabase_service_role_key", "") or getattr(
            settings, "supabase_anon_key", ""
        )
        if auth_key:
            return SupabaseResourceStorage(
                url=settings.supabase_url,
                key=auth_key,
                bucket=getattr(settings, "supabase_storage_bucket", "course-resources"),
            )
    return LocalResourceStorage(Path(settings.resource_dir))
