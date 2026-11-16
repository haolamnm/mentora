"""HTTP acceptance tests for FG9 course resources."""

from pathlib import Path

from helpers import login

from mentora import main
from mentora.features.resources.storage import LocalResourceStorage

PDF = b"%PDF-1.7\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n"


def upload(client, filename="notes.pdf", content=PDF, content_type="application/pdf"):
    return client.post(
        "/api/resources",
        data={
            "course_code": "CS162",
            "title": "AVL notes",
            "topic": "Rotations",
            "week": "6",
        },
        files={"file": (filename, content, content_type)},
    )


def test_mentor_uploads_and_learner_downloads_resource(client, tmp_path: Path):
    main.resources.storage = LocalResourceStorage(tmp_path)
    login(client, "mentor-hao")

    created = upload(client)
    assert created.status_code == 201, created.text
    resource = created.json()
    assert resource["filename"] == "notes.pdf"
    assert "storage_key" not in resource

    login(client)
    listed = client.get("/api/resources", params={"course_code": "cs162"})
    assert listed.status_code == 200
    assert listed.json()["total"] == 1

    downloaded = client.get(f"/api/resources/{resource['id']}/download")
    assert downloaded.status_code == 200
    assert downloaded.content == PDF
    assert "notes.pdf" in downloaded.headers["content-disposition"]


def test_only_mentors_can_upload_and_invalid_files_are_not_persisted(
    client, tmp_path: Path
):
    main.resources.storage = LocalResourceStorage(tmp_path)
    login(client)
    assert upload(client).status_code == 403

    login(client, "mentor-hao")
    rejected = upload(client, "notes.exe", b"not a pdf", "application/octet-stream")
    assert rejected.status_code == 422
    assert client.get("/api/resources").json()["total"] == 0


def test_removed_resource_cannot_be_downloaded(client, tmp_path: Path):
    main.resources.storage = LocalResourceStorage(tmp_path)
    login(client, "mentor-hao")
    resource = upload(client).json()

    assert client.delete(f"/api/resources/{resource['id']}").status_code == 204
    assert client.delete(f"/api/resources/{resource['id']}").status_code == 204

    login(client)
    assert client.get(f"/api/resources/{resource['id']}/download").status_code == 404
