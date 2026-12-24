"""HTTP acceptance tests for FG9 course resources."""

from pathlib import Path
from uuid import uuid4

import pytest
from helpers import login

from mentora import main
from mentora.core.db import db
from mentora.features.resources.storage import LocalResourceStorage

PDF = b"%PDF-1.7\n1 0 obj\n<< /Type /Catalog >>\nendobj\n%%EOF\n"


def upload(
    client,
    filename="notes.pdf",
    content=PDF,
    content_type="application/pdf",
    course_code="CS162",
):
    return client.post(
        "/api/resources",
        data={
            "course_code": course_code,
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


def test_only_the_owner_can_remove_a_resource(client, tmp_path: Path):
    main.resources.storage = LocalResourceStorage(tmp_path)
    login(client, "mentor-hao")
    resource = upload(client).json()

    login(client)  # learner-tri
    denied = client.delete(f"/api/resources/{resource['id']}")
    assert denied.status_code == 403
    assert denied.json()["detail"]["code"] == "mentor_required"

    client.cookies.clear()
    assert client.delete(f"/api/resources/{resource['id']}").status_code == 401

    login(client, "admin-demo")  # an administrator is still not the mentor owner
    assert client.delete(f"/api/resources/{resource['id']}").status_code == 403

    login(client)  # the resource is untouched
    assert client.get(f"/api/resources/{resource['id']}/download").status_code == 200


def test_reports_and_moderation_hide_and_restore_a_resource(client, tmp_path: Path):
    main.resources.storage = LocalResourceStorage(tmp_path)
    login(client, "mentor-hao")
    resource = upload(client).json()

    login(client)  # learner-tri
    first = client.post(
        f"/api/resources/{resource['id']}/reports",
        json={"reason": "The solutions are incorrect."},
    )
    assert first.status_code == 201, first.text
    report_id = first.json()["id"]
    assert first.json()["status"] == "open"

    duplicate = client.post(
        f"/api/resources/{resource['id']}/reports",
        json={"reason": "The solutions are incorrect."},
    )
    assert duplicate.status_code == 409
    assert duplicate.json()["detail"]["code"] == "report_exists"

    assert client.get("/api/resources/admin/reports").status_code == 403
    denied = client.post(
        f"/api/resources/{resource['id']}/moderation",
        json={"action": "hide", "reason": "Confirmed."},
    )
    assert denied.status_code == 403

    login(client, "admin-demo")
    queue = client.get("/api/resources/admin/reports").json()
    assert queue["total"] == 1
    assert queue["items"][0]["id"] == report_id

    hidden = client.post(
        f"/api/resources/{resource['id']}/moderation",
        params={"report_id": report_id},
        json={"action": "hide", "reason": "Confirmed incorrect content."},
    )
    assert hidden.status_code == 200, hidden.text
    assert hidden.json()["status"] == "hidden"

    # Repeating the decision is safe and leaves another audit row.
    again = client.post(
        f"/api/resources/{resource['id']}/moderation",
        params={"report_id": report_id},
        json={"action": "hide", "reason": "Still confirmed."},
    )
    assert again.status_code == 200, again.text

    # Hidden content is invisible to learners and cannot be downloaded/reported.
    login(client)
    assert client.get("/api/resources").json()["total"] == 0
    assert client.get(f"/api/resources/{resource['id']}/download").status_code == 404
    assert (
        client.post(
            f"/api/resources/{resource['id']}/reports",
            json={"reason": "Report the hidden row."},
        ).status_code
        == 404
    )

    login(client, "admin-demo")
    restored = client.post(
        f"/api/resources/{resource['id']}/moderation",
        json={"action": "restore", "reason": "Owner corrected the file."},
    )
    assert restored.status_code == 200, restored.text
    assert restored.json()["status"] == "active"

    login(client)
    assert client.get("/api/resources").json()["total"] == 1
    assert client.get(f"/api/resources/{resource['id']}/download").status_code == 200


def test_moderation_rejects_a_report_from_another_resource(client, tmp_path: Path):
    main.resources.storage = LocalResourceStorage(tmp_path)
    login(client, "mentor-hao")
    first = upload(client).json()
    second = upload(client).json()

    login(client)
    report = client.post(
        f"/api/resources/{first['id']}/reports",
        json={"reason": "Broken file."},
    ).json()

    login(client, "admin-demo")
    response = client.post(
        f"/api/resources/{second['id']}/moderation",
        params={"report_id": report["id"]},
        json={"action": "hide", "reason": "Wrong target."},
    )
    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "report_not_found"

    login(client)
    assert client.get(f"/api/resources/{second['id']}/download").status_code == 200


def test_admin_can_dismiss_report_without_changing_resource(client, tmp_path: Path):
    main.resources.storage = LocalResourceStorage(tmp_path)
    login(client, "mentor-hao")
    resource = upload(client).json()

    login(client)
    report = client.post(
        f"/api/resources/{resource['id']}/reports",
        json={"reason": "The report lacks enough context."},
    ).json()

    login(client, "admin-demo")
    dismissed = client.post(
        f"/api/resources/{resource['id']}/moderation",
        params={"report_id": report["id"]},
        json={"action": "dismiss", "reason": "Reviewed; no policy issue found."},
    )
    assert dismissed.status_code == 200, dismissed.text
    assert dismissed.json()["action"] == "dismiss"
    assert dismissed.json()["status"] == "active"
    assert client.get("/api/resources/admin/reports").json()["total"] == 0

    with db() as conn:
        audit = conn.execute(
            "SELECT action,reason FROM moderation_actions WHERE report_id=%s",
            (report["id"],),
        ).fetchone()
        saved_report = conn.execute(
            "SELECT status,resolved_at FROM resource_reports WHERE id=%s",
            (report["id"],),
        ).fetchone()
    assert audit["action"] == "dismiss"
    assert audit["reason"] == "Reviewed; no policy issue found."
    assert saved_report["status"] == "dismissed"
    assert saved_report["resolved_at"] is not None

    login(client)
    assert client.get(f"/api/resources/{resource['id']}/download").status_code == 200


def test_catalogue_is_admin_writable_and_codes_are_immutable(client):
    suffix = uuid4().hex[:6]
    code = f"t{suffix}"
    name = f"FG9 test course {suffix}"

    login(client)  # learner-tri
    assert (
        client.post(
            "/api/resources/catalogue",
            json={"code": code, "name": name, "level": "university"},
        ).status_code
        == 403
    )
    assert (
        client.put(
            f"/api/resources/catalogue/{code}",
            json={"code": code, "name": name, "level": "university"},
        ).status_code
        == 403
    )

    login(client, "admin-demo")
    created = client.post(
        "/api/resources/catalogue",
        json={"code": code, "name": name, "level": "university"},
    )
    assert created.status_code == 201, created.text
    assert created.json()["code"] == code

    duplicate_code = client.post(
        "/api/resources/catalogue",
        json={"code": code, "name": f"Other {suffix}", "level": ""},
    )
    assert duplicate_code.status_code == 409

    duplicate_name = client.post(
        "/api/resources/catalogue",
        json={"code": f"x{suffix}", "name": name.upper(), "level": ""},
    )
    assert duplicate_name.status_code == 409

    updated = client.put(
        f"/api/resources/catalogue/{code}",
        json={"code": code, "name": f"{name} revised", "level": "college"},
    )
    assert updated.status_code == 200, updated.text
    assert updated.json()["name"] == f"{name} revised"
    assert updated.json()["level"] == "college"

    immutable = client.put(
        f"/api/resources/catalogue/{code}",
        json={"code": f"z{suffix}", "name": name, "level": ""},
    )
    assert immutable.status_code == 422
    assert immutable.json()["detail"]["code"] == "course_code_immutable"

    unknown = client.put(
        f"/api/resources/catalogue/u{suffix}",
        json={"code": f"u{suffix}", "name": name, "level": ""},
    )
    assert unknown.status_code == 404

    login(client)  # the catalogue is readable by any signed-in user
    catalogue = client.get("/api/resources/catalogue")
    assert catalogue.status_code == 200
    assert code in [item["code"] for item in catalogue.json()["items"]]


def test_oversize_upload_is_rejected_and_leaves_no_orphan(client, tmp_path: Path):
    main.resources.storage = LocalResourceStorage(tmp_path, max_bytes=8)
    login(client, "mentor-hao")

    response = upload(client)
    assert response.status_code == 422
    assert response.json()["detail"]["code"] == "invalid_resource"
    assert client.get("/api/resources").json()["total"] == 0
    assert list(tmp_path.iterdir()) == []


def test_unknown_course_or_traversal_name_never_persists(client, tmp_path: Path):
    main.resources.storage = LocalResourceStorage(tmp_path)
    login(client, "mentor-hao")

    missing_course = upload(client, course_code="NOSUCH")
    assert missing_course.status_code == 422
    assert missing_course.json()["detail"]["code"] == "course_not_found"

    traversal = upload(client, filename="../evil.pdf")
    assert traversal.status_code == 422
    assert traversal.json()["detail"]["code"] == "invalid_resource"

    assert client.get("/api/resources").json()["total"] == 0
    assert list(tmp_path.iterdir()) == []


def test_missing_storage_object_is_not_downloadable(client, tmp_path: Path):
    main.resources.storage = LocalResourceStorage(tmp_path)
    login(client, "mentor-hao")
    resource = upload(client).json()

    with db() as conn:
        key = conn.execute(
            "SELECT storage_key FROM resources WHERE id=%s", (resource["id"],)
        ).fetchone()["storage_key"]
    (tmp_path / key).unlink()

    login(client)
    response = client.get(f"/api/resources/{resource['id']}/download")
    assert response.status_code == 404
    assert response.json()["detail"]["code"] == "resource_not_found"


def test_admin_lists_moderated_rows_and_can_restore_without_a_report(
    client, tmp_path: Path
):
    main.resources.storage = LocalResourceStorage(tmp_path)
    login(client, "mentor-hao")
    resource = upload(client).json()

    login(client, "admin-demo")
    hidden = client.post(
        f"/api/resources/{resource['id']}/moderation",
        json={"action": "hide", "reason": "Temporarily withdrawn."},
    )
    assert hidden.status_code == 200, hidden.text

    # A learner never sees the hidden row; an administrator does, so a UI can restore it.
    login(client)
    assert client.get("/api/resources").json()["total"] == 0
    login(client, "admin-demo")
    admin_list = client.get("/api/resources").json()
    assert admin_list["total"] == 1
    assert admin_list["items"][0]["status"] == "hidden"

    restored = client.post(
        f"/api/resources/{resource['id']}/moderation",
        json={"action": "restore", "reason": "Withdrawal lifted."},
    )
    assert restored.status_code == 200, restored.text
    assert restored.json()["status"] == "active"

    login(client)
    assert client.get("/api/resources").json()["total"] == 1


def test_download_supports_an_inline_preview_disposition(client, tmp_path: Path):
    main.resources.storage = LocalResourceStorage(tmp_path)
    login(client, "mentor-hao")
    resource = upload(client).json()

    login(client)
    download = client.get(f"/api/resources/{resource['id']}/download")
    assert download.headers["content-disposition"].startswith("attachment;")
    assert download.headers["x-content-type-options"] == "nosniff"

    preview = client.get(
        f"/api/resources/{resource['id']}/download", params={"disposition": "inline"}
    )
    assert preview.status_code == 200
    assert preview.content == PDF
    assert preview.headers["content-disposition"].startswith("inline;")

    invalid = client.get(
        f"/api/resources/{resource['id']}/download",
        params={"disposition": "attachment; filename=evil"},
    )
    assert invalid.status_code == 422


def test_removed_resource_cannot_be_restored_or_hidden_by_admin(client, tmp_path: Path):
    main.resources.storage = LocalResourceStorage(tmp_path)
    login(client, "mentor-hao")
    resource = upload(client).json()
    assert client.delete(f"/api/resources/{resource['id']}").status_code == 204
    assert list(tmp_path.iterdir()) == []

    login(client, "admin-demo")
    for action in ("restore", "hide"):
        res = client.post(
            f"/api/resources/{resource['id']}/moderation",
            json={"action": action, "reason": "Attempt to resurrect removed file."},
        )
        assert res.status_code == 409, res.text
        assert res.json()["detail"]["code"] == "resource_removed"

    login(client)
    assert client.get(f"/api/resources/{resource['id']}/download").status_code == 404


def test_admin_remove_deletes_storage_object(client, tmp_path: Path):
    main.resources.storage = LocalResourceStorage(tmp_path)
    login(client, "mentor-hao")
    resource = upload(client).json()
    assert len(list(tmp_path.iterdir())) == 1

    login(client, "admin-demo")
    removed = client.post(
        f"/api/resources/{resource['id']}/moderation",
        json={"action": "remove", "reason": "Policy violation."},
    )
    assert removed.status_code == 200, removed.text
    assert removed.json()["status"] == "removed"
    assert "storage_key" not in removed.json()
    assert list(tmp_path.iterdir()) == []

    login(client)
    assert client.get(f"/api/resources/{resource['id']}/download").status_code == 404


def test_download_keeps_a_vietnamese_filename(client, tmp_path: Path):
    main.resources.storage = LocalResourceStorage(tmp_path)
    login(client, "mentor-hao")
    made = upload(client, filename="Đề cương.pdf").json()
    got = client.get(f"/api/resources/{made['id']}/download")
    assert got.status_code == 200
    header = got.headers["content-disposition"]
    assert "filename*=UTF-8''%C4%90%E1%BB%81%20c%C6%B0%C6%A1ng.pdf" in header


def test_repeating_a_removal_finishes_a_failed_file_deletion(client, tmp_path: Path):
    class FailsOnce(LocalResourceStorage):
        failed = False

        def delete(self, key):
            if not self.failed:
                self.failed = True
                raise OSError("storage is down")
            super().delete(key)

    main.resources.storage = FailsOnce(tmp_path)
    login(client, "mentor-hao")
    resource = upload(client).json()
    with pytest.raises(OSError):
        client.delete(f"/api/resources/{resource['id']}")
    assert len(list(tmp_path.iterdir())) == 1

    assert client.delete(f"/api/resources/{resource['id']}").status_code == 204
    assert list(tmp_path.iterdir()) == []
