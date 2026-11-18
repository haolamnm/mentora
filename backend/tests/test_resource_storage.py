"""Storage-only tests for S4-26 (SCRUM-78); no database or HTTP seam needed yet."""

from pathlib import Path

import pytest

from mentora.features.resources.storage import (
    LocalResourceStorage,
    ResourceNotFound,
    ResourceRejected,
)

PDF = b"%PDF-1.7\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n"


@pytest.fixture()
def storage(tmp_path: Path) -> LocalResourceStorage:
    return LocalResourceStorage(tmp_path)


def test_saves_and_reads_a_pdf(storage: LocalResourceStorage) -> None:
    stored = storage.save("avl-notes.pdf", PDF, "application/pdf")

    assert stored.filename == "avl-notes.pdf"
    assert stored.content_type == "application/pdf"
    assert stored.size_bytes == len(PDF)
    assert storage.read(stored.key) == PDF


def test_key_is_opaque_and_does_not_reuse_the_client_name(
    storage: LocalResourceStorage,
) -> None:
    stored = storage.save("avl-notes.pdf", PDF, "application/pdf")

    assert stored.key != stored.filename
    assert "avl-notes" not in stored.key
    assert stored.key.endswith(".pdf")
    assert len(stored.key) == len("0" * 32 + ".pdf")


def test_two_uploads_get_distinct_keys(storage: LocalResourceStorage) -> None:
    first = storage.save("notes.pdf", PDF, "application/pdf")
    second = storage.save("notes.pdf", PDF, "application/pdf")

    assert first.key != second.key


def test_accepts_a_pdf_header_with_leading_bytes(storage: LocalResourceStorage) -> None:
    stored = storage.save("notes.pdf", b"\n" + PDF, "application/pdf")

    assert storage.read(stored.key).startswith(b"\n%PDF-")


@pytest.mark.parametrize(
    "filename",
    [
        "../evil.pdf",
        "..\\evil.pdf",
        "/etc/passwd.pdf",
        "C:\\evil.pdf",
        "notes.txt",
        "notes.pdf ",
        "",
        "..",
    ],
)
def test_rejects_unsafe_or_non_pdf_names(
    storage: LocalResourceStorage, filename: str
) -> None:
    with pytest.raises(ResourceRejected):
        storage.save(filename, PDF, "application/pdf")


def test_normalises_the_pdf_extension_case(storage: LocalResourceStorage) -> None:
    stored = storage.save("NOTES.PDF", PDF, "application/pdf")

    assert stored.filename == "NOTES.PDF"


def test_rejects_a_non_pdf_declared_type(storage: LocalResourceStorage) -> None:
    with pytest.raises(ResourceRejected):
        storage.save("notes.pdf", PDF, "image/png")


def test_rejects_content_without_the_pdf_header(
    storage: LocalResourceStorage,
) -> None:
    with pytest.raises(ResourceRejected):
        storage.save("notes.pdf", b"not a pdf", "application/pdf")


def test_rejects_an_empty_file(storage: LocalResourceStorage) -> None:
    with pytest.raises(ResourceRejected):
        storage.save("notes.pdf", b"", "application/pdf")


def test_rejects_a_file_over_the_limit(tmp_path: Path) -> None:
    storage = LocalResourceStorage(tmp_path, max_bytes=8)

    with pytest.raises(ResourceRejected):
        storage.save("notes.pdf", b"%PDF-1234", "application/pdf")


def test_read_rejects_unknown_and_traversal_keys(
    storage: LocalResourceStorage,
) -> None:
    for key in ("0" * 32 + ".pdf", "../../etc/passwd", "notes.pdf"):
        with pytest.raises(ResourceNotFound):
            storage.read(key)


def test_delete_removes_the_file_and_is_idempotent(
    storage: LocalResourceStorage,
) -> None:
    stored = storage.save("notes.pdf", PDF, "application/pdf")

    storage.delete(stored.key)
    with pytest.raises(ResourceNotFound):
        storage.read(stored.key)
    storage.delete(stored.key)


def test_delete_rejects_a_traversal_key(storage: LocalResourceStorage) -> None:
    with pytest.raises(ResourceNotFound):
        storage.delete("../../etc/passwd")


def test_constructing_storage_touches_no_filesystem(tmp_path):
    """The app builds storage at import; a read-only host must still boot (Vercel)."""
    root = tmp_path / "does" / "not" / "exist"
    storage = LocalResourceStorage(root)
    assert not root.exists()
    with pytest.raises(ResourceNotFound):
        storage.read("0" * 32 + ".pdf")
    storage.delete("0" * 32 + ".pdf")  # still a no-op with no directory
    stored = storage.save("notes.pdf", b"%PDF-1.4 x", "application/pdf")
    assert (root / stored.key).read_bytes() == b"%PDF-1.4 x"
