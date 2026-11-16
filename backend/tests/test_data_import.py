"""CSV import tests (T007): parsing, provenance, privacy and idempotency."""

from pathlib import Path

import pytest

from mentora import main
from mentora.core.db import db
from mentora.features.admin.imports import ImportService, _split

FIXTURES = Path(__file__).parent / "fixtures" / "data_foundation"


@pytest.fixture()
def clean_imports():
    main.initialize()
    with db() as conn:
        conn.execute("DELETE FROM student_directory")
        conn.execute("DELETE FROM mentor_profile_sources")
        conn.execute("DELETE FROM mentor_profiles WHERE user_id LIKE 'ext-%'")
        conn.execute("DELETE FROM users WHERE id LIKE 'ext-%'")
        conn.execute("DELETE FROM classes WHERE source_id IS NOT NULL")
        conn.execute("DELETE FROM import_batches")
    yield


def service():
    return ImportService(db)


def test_apply_imports_roster_tutors_and_classes(clean_imports):
    report = service().apply(
        FIXTURES / "user.csv",
        FIXTURES / "tutor.csv",
        FIXTURES / "course.csv",
        approve_status_mapping=True,
        operator="test",
    )
    assert report["state"] in ("completed", "partial")
    assert report["roster"]["inserted"] == 3
    assert report["tutors"]["inserted"] == 3
    assert report["classes"]["inserted"] == 4
    with db() as conn:
        students = conn.execute(
            "SELECT student_number,email FROM student_directory ORDER BY student_number"
        ).fetchall()
        assert [s["student_number"] for s in students] == [
            "20999901",
            "20999902",
            "20999903",
        ]
        assert all(s["email"] == s["email"].lower() for s in students)
        # Roster rows never create platform accounts.
        users = conn.execute(
            "SELECT count(*) AS n FROM users WHERE id IN ('20999901','20999902','20999903')"
        ).fetchone()["n"]
        assert users == 0
        # Imported profiles are owned by deterministic placeholders and stay
        # unpublished and unreviewed.
        profiles = conn.execute(
            """SELECT user_id,publication_state,review_state,published
            FROM mentor_profiles WHERE user_id LIKE 'ext-%' ORDER BY user_id"""
        ).fetchall()
        assert [p["user_id"] for p in profiles] == [
            "ext-trungtamdaykem-80001",
            "ext-trungtamdaykem-80002",
            "ext-trungtamdaykem-80003",
        ]
        assert all(
            p["publication_state"] == "draft"
            and p["review_state"] == "pending"
            and p["published"] is False
            for p in profiles
        )
        placeholders = conn.execute(
            "SELECT id,role FROM users WHERE id LIKE 'ext-%' ORDER BY id"
        ).fetchall()
        assert [p["role"] for p in placeholders] == ["mentor", "mentor", "mentor"]
        roles = conn.execute(
            "SELECT user_id FROM user_roles WHERE user_id LIKE 'ext-%' ORDER BY user_id"
        ).fetchall()
        assert len(roles) == 3
        classes = conn.execute(
            "SELECT status FROM classes WHERE source_id IS NOT NULL ORDER BY source_id"
        ).fetchall()
        assert [c["status"] for c in classes] == ["open", "open", "assigned", "open"]


def test_graduation_year_zero_is_unknown_and_salary_is_never_persisted(clean_imports):
    service().apply(
        FIXTURES / "user.csv",
        FIXTURES / "tutor.csv",
        FIXTURES / "course.csv",
        approve_status_mapping=True,
        operator="test",
    )
    with db() as conn:
        teacher = conn.execute(
            """SELECT graduation_year FROM mentor_profiles WHERE public_name='Trần Giáo Viên Mẫu'"""
        ).fetchone()
        assert teacher["graduation_year"] is None
        salary_columns = conn.execute(
            """SELECT column_name FROM information_schema.columns
            WHERE table_name IN ('classes','class_private_details')
            AND column_name ILIKE '%lương%'"""
        ).fetchall()
        assert salary_columns == []
        assert (
            "salary"
            not in conn.execute(
                "SELECT string_agg(column_name,',') AS cols FROM information_schema.columns WHERE table_name='classes'"
            )
            .fetchone()["cols"]
            .lower()
        )


def test_quoted_commas_and_online_delivery_parse(clean_imports):
    service().apply(
        FIXTURES / "user.csv",
        FIXTURES / "tutor.csv",
        FIXTURES / "course.csv",
        approve_status_mapping=True,
        operator="test",
    )
    with db() as conn:
        tutor = conn.execute(
            """SELECT school,bio,email FROM mentor_profiles
            WHERE public_name='Lê Thị Mẫu Gia Sư'"""
        ).fetchone()
        assert tutor["school"] == "ĐH KHXH&NV, ĐHQG HCM"
        assert tutor["bio"] == "3 năm kinh nghiệm dạy Toán"
        assert tutor["email"] == "lethimaugiasu@gmail.com"
        class_sessions = conn.execute(
            """SELECT sessions_per_week,schedule_summary FROM classes
            WHERE source_id=70001"""
        ).fetchone()
        assert class_sessions["sessions_per_week"] == 2
        assert "90 phút" in class_sessions["schedule_summary"]


def test_unmapped_and_invalid_labels_become_issues(clean_imports):
    report = service().apply(
        FIXTURES / "user.csv",
        FIXTURES / "tutor.csv",
        FIXTURES / "course.csv",
        approve_status_mapping=True,
        operator="test",
    )
    codes = {issue["code"] for issue in report["issues"]}
    assert "unmapped_subject" in codes
    assert "invalid_subject" in codes
    with db() as conn:
        # The junk subject never becomes a canonical subject or a class link.
        junk = conn.execute(
            "SELECT 1 FROM subjects WHERE name ILIKE '%tuyển dụng%'"
        ).fetchone()
        assert junk is None
        count = conn.execute(
            """SELECT count(*) AS n FROM import_issues WHERE code='invalid_subject'"""
        ).fetchone()["n"]
        assert count >= 1


def test_rerun_same_checksums_does_not_duplicate(clean_imports):
    first = service().apply(
        FIXTURES / "user.csv",
        FIXTURES / "tutor.csv",
        FIXTURES / "course.csv",
        approve_status_mapping=True,
        operator="test",
    )
    second = service().apply(
        FIXTURES / "user.csv",
        FIXTURES / "tutor.csv",
        FIXTURES / "course.csv",
        approve_status_mapping=True,
        operator="test",
    )
    assert second["unchanged"] is True or all(
        second[key]["inserted"] == 0 for key in ("roster", "tutors", "classes")
    )
    assert first["roster"]["inserted"] == 3
    with db() as conn:
        assert (
            conn.execute("SELECT count(*) AS n FROM student_directory").fetchone()["n"]
            == 3
        )


def test_split_handles_comma_plus_and_spaced_hyphen():
    assert _split("Lớp 9 + Lớp 10") == ["Lớp 9", "Lớp 10"]
    assert _split("Lý - Hóa") == ["Lý", "Hóa"]
    assert _split("Luyện thi Trần Đại Nghĩa") == ["Luyện thi Trần Đại Nghĩa"]


def test_class_area_is_coarse(clean_imports):
    service().apply(
        FIXTURES / "user.csv",
        FIXTURES / "tutor.csv",
        FIXTURES / "course.csv",
        approve_status_mapping=True,
        operator="test",
    )
    with db() as conn:
        rows = conn.execute(
            "SELECT source_id,area_id FROM classes ORDER BY source_id"
        ).fetchall()
    assert rows[0]["area_id"] is not None


def test_class_area_is_null_when_no_alias_matches(clean_imports):
    with db() as conn:
        assert service()._class_area_id(conn, "123 Đường Không Có, Xã Lạ") is None


def test_status_mapping_requires_owner_approval(clean_imports):
    report = service().apply(
        FIXTURES / "user.csv",
        FIXTURES / "tutor.csv",
        FIXTURES / "course.csv",
        approve_status_mapping=False,
        operator="test",
    )
    assert report["state"] == "refused"
    with db() as conn:
        assert conn.execute("SELECT count(*) AS n FROM classes").fetchone()["n"] == 0


def test_dry_run_reports_without_writing(clean_imports):
    report = service().dry_run(
        FIXTURES / "user.csv",
        FIXTURES / "tutor.csv",
        FIXTURES / "course.csv",
    )
    assert report["roster"]["input"] == 3
    assert report["tutors"]["input"] == 3
    assert report["classes"]["input"] == 4
    with db() as conn:
        assert (
            conn.execute("SELECT count(*) AS n FROM student_directory").fetchone()["n"]
            == 0
        )
        assert (
            conn.execute("SELECT count(*) AS n FROM import_batches").fetchone()["n"]
            == 0
        )


def test_partial_failure_marks_batch_partial(tmp_path, clean_imports):
    broken = tmp_path / "user.csv"
    broken.write_text(
        "STT,MSSV,Họ và Tên,Email\n"
        "1,20999901,NGUYỄN THỊ MẪU,20999901@student.hcmus.edu.vn\n"
        "2,,HỒ SƠ HỎNG,bad-email\n",
        encoding="utf-8",
    )
    report = service().apply(
        broken,
        FIXTURES / "tutor.csv",
        FIXTURES / "course.csv",
        approve_status_mapping=True,
        operator="test",
    )
    assert report["state"] == "partial"
    assert report["roster"]["rejected"] == 1
    with db() as conn:
        assert (
            conn.execute("SELECT count(*) AS n FROM student_directory").fetchone()["n"]
            == 1
        )
