"""CSV parsing and normalization for the three source datasets (US1, US5).

Server-side only: the browser never reaches this module. Salary columns are
dropped before staging, and reports never carry names, student numbers, emails,
addresses, raw student notes, salaries or connection strings.
"""

import csv
import hashlib
import re
import unicodedata
from pathlib import Path

from mentora.features.directory.repository import DirectoryRepository

OCCUPATION_MAP = {
    "sinh vien": "student",
    "giao vien": "teacher",
    "đa tot nghiep": "graduate",
}

STATUS_MAP = {
    "lop chua giao": "open",
    "lop đang can gia su.": "open",
    "lop đa giao": "assigned",
}

SESSION_RE = re.compile(r"(\d+)\s*buổi\s*/\s*tuần", re.IGNORECASE)
MINUTES_RE = re.compile(r"(\d+)\s*phút\s*/\s*buổi", re.IGNORECASE)
JUNK_SUBJECT_RE = re.compile(r"tuyen dung", re.IGNORECASE)
AREA_PREFIX_RE = re.compile(r"^(quan|huyen|thanh pho|tp\.?)\s+", re.IGNORECASE)

REPORT_ISSUE_FIELDS = ("row_number", "entity", "field", "code")


def normalize_label(value: str) -> str:
    """Fold case, whitespace and Vietnamese diacritics for alias matching."""
    decomposed = unicodedata.normalize("NFD", value or "")
    without_marks = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return " ".join(without_marks.casefold().split())


def file_checksum(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _rows(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for index, row in enumerate(csv.DictReader(handle), start=2):
            yield index, row


def _split(value):
    parts = re.split(r"\s*,\s*|\s*\+\s*|\s+-\s+", value or "")
    return [item.strip() for item in parts if item.strip()]


def _issue(row_number, entity, field, code, raw_label=None):
    return {
        "row_number": row_number,
        "entity": entity,
        "field": field,
        "code": code,
        "raw_label": raw_label,
    }


class Parsed:
    def __init__(self, records, issues, rows, rejected=0, metrics=None):
        self.records = records
        self.issues = issues
        self.rows = rows
        self.rejected = rejected
        self.metrics = metrics or {}

    def summary(self):
        return {
            "input": self.rows,
            "valid": len(self.records),
            "rejected": self.rejected,
            **self.metrics,
        }


class ImportService:
    def __init__(self, db):
        self.db = db
        self.repo = DirectoryRepository()

    # -- parsing -----------------------------------------------------------

    def parse_roster(self, path):
        path = Path(path)
        records, issues, rows, rejected = [], [], 0, 0
        for row_number, row in _rows(path):
            rows += 1
            student_number = (row.get("MSSV") or "").strip()
            full_name = (row.get("Họ và Tên") or "").strip()
            email = (row.get("Email") or "").strip().lower()
            if not student_number or not full_name or "@" not in email:
                rejected += 1
                issues.append(_issue(row_number, "roster", "row", "invalid_row"))
                continue
            records.append(
                {
                    "student_number": student_number,
                    "full_name": full_name,
                    "email": email,
                }
            )
        return Parsed(records, issues, rows, rejected)

    def parse_tutors(self, path):
        path = Path(path)
        records, issues, rows, rejected, unknown_years = [], [], 0, 0, 0
        for row_number, row in _rows(path):
            rows += 1
            raw_id = (row.get("Mã số") or "").strip()
            public_name = (row.get("Tên gia sư") or "").strip()
            if not raw_id.isdigit() or not public_name:
                rejected += 1
                issues.append(_issue(row_number, "tutor", "row", "invalid_row"))
                continue
            occupation_raw = (row.get("Hiện là") or "").strip()
            occupation = OCCUPATION_MAP.get(normalize_label(occupation_raw))
            if occupation_raw and not occupation:
                issues.append(
                    _issue(
                        row_number,
                        "tutor",
                        "occupation",
                        "unmapped_occupation",
                        occupation_raw,
                    )
                )
            year_raw = (row.get("Năm tốt nghiệp") or "").strip()
            graduation_year = None
            if not year_raw or year_raw == "0":
                unknown_years += 1
            elif year_raw.isdigit() and 1900 <= int(year_raw) <= 2100:
                graduation_year = int(year_raw)
            else:
                issues.append(
                    _issue(
                        row_number,
                        "tutor",
                        "graduation_year",
                        "invalid_graduation_year",
                        year_raw,
                    )
                )
            level_labels = _split(row.get("Nhận dạy"))
            records.append(
                {
                    "row_number": row_number,
                    "source_id": int(raw_id),
                    "public_name": public_name,
                    "occupation": occupation,
                    "school": (row.get("Trường") or "").strip(),
                    "major": (row.get("Chuyên ngành") or "").strip(),
                    "graduation_year": graduation_year,
                    "levels": [
                        item
                        for item in level_labels
                        if normalize_label(item) != "online"
                    ],
                    "subjects": _split(row.get("Các môn")),
                    "areas": _split(row.get("Khu vực")),
                    "note": (row.get("Thông tin khác") or "").strip(),
                }
            )
        return Parsed(
            records,
            issues,
            rows,
            rejected,
            {"unknown_graduation_years": unknown_years},
        )

    def parse_classes(self, path):
        path = Path(path)
        records, issues, rows, rejected = [], [], 0, 0
        for row_number, row in _rows(path):
            rows += 1
            raw_id = (row.get("Mã lớp") or "").strip()
            if not raw_id.isdigit():
                rejected += 1
                issues.append(_issue(row_number, "class", "row", "invalid_row"))
                continue
            status_raw = (row.get("Trạng thái") or "").strip()
            status = STATUS_MAP.get(normalize_label(status_raw))
            if not status:
                issues.append(
                    _issue(
                        row_number,
                        "class",
                        "status",
                        "unmapped_status",
                        status_raw,
                    )
                )
                status = "open"
            subjects = []
            for label in _split(row.get("Môn")):
                if JUNK_SUBJECT_RE.search(normalize_label(label)):
                    issues.append(
                        _issue(row_number, "class", "subject", "invalid_subject", label)
                    )
                else:
                    subjects.append(label)
            schedule = (row.get("Số buổi") or "").strip()
            sessions = SESSION_RE.search(schedule)
            minutes = MINUTES_RE.search(schedule)
            sessions_per_week = int(sessions.group(1)) if sessions else None
            minutes_per_session = int(minutes.group(1)) if minutes else None
            summary_parts = []
            if sessions_per_week:
                summary_parts.append(f"{sessions_per_week} buổi/tuần")
            if minutes_per_session:
                summary_parts.append(f"{minutes_per_session} phút/buổi")
            records.append(
                {
                    "row_number": row_number,
                    "source_id": int(raw_id),
                    "status": status,
                    "subjects": subjects,
                    "levels": _split(row.get("Lớp")),
                    "address": (row.get("Địa chỉ") or "").strip(),
                    "sessions_per_week": sessions_per_week,
                    "schedule_summary": " · ".join(summary_parts),
                    "schedule": (row.get("Thời gian") or "").strip(),
                    "requirements": (row.get("Yêu cầu") or "").strip(),
                }
            )
        return Parsed(records, issues, rows, rejected)

    # -- reports -----------------------------------------------------------

    def parse_report(self, sources):
        parsed = self._parse_sources(sources)
        return self._report(parsed, dry_run=True)

    def dry_run(self, roster, tutors, classes):
        return self.parse_report(
            {"roster": roster, "tutors": tutors, "classes": classes}
        )

    def _parse_sources(self, sources):
        parsers = {
            "roster": self.parse_roster,
            "tutors": self.parse_tutors,
            "classes": self.parse_classes,
        }
        return {key: parsers[key](path) for key, path in sources.items()}

    def _report(self, parsed, dry_run, batches=None, apply_issues=None):
        report = {
            "dry_run": dry_run,
            "status_totals": {"open": 0, "assigned": 0},
            "issues": [],
        }
        for key, result in parsed.items():
            report[key] = result.summary()
            if key == "classes":
                for record in result.records:
                    report["status_totals"][record["status"]] += 1
            for issue in result.issues:
                report["issues"].append(
                    {field: issue[field] for field in REPORT_ISSUE_FIELDS}
                )
        if batches:
            for key, batch in batches.items():
                report[key]["batch_id"] = batch["batch_id"]
                report[key]["checksum"] = batch["checksum"]
                report[key].update(
                    {name: batch[name] for name in ("inserted", "updated", "unchanged")}
                )
        for issue in apply_issues or []:
            report["issues"].append(
                {field: issue[field] for field in REPORT_ISSUE_FIELDS}
            )
        return report

    # -- apply -------------------------------------------------------------

    def apply(
        self,
        roster,
        tutors,
        classes,
        approve_status_mapping=False,
        operator=None,
    ):
        if not approve_status_mapping:
            return {"state": "refused", "reason": "status_mapping_not_approved"}
        sources = {"roster": roster, "tutors": tutors, "classes": classes}
        parsed = self._parse_sources(sources)
        batches, apply_issues = {}, []
        with self.db() as conn:
            for key, result in parsed.items():
                batches[key] = self._apply_dataset(
                    conn, key, sources[key], result, operator
                )
                apply_issues.extend(batches[key].pop("apply_issues", []))
            report = self._report(parsed, dry_run=False, batches=batches)
        report["issues"].extend(
            {field: issue[field] for field in REPORT_ISSUE_FIELDS}
            for issue in apply_issues
        )
        report["unchanged"] = all(batch["unchanged"] for batch in batches.values())
        report["state"] = "partial" if report["issues"] else "completed"
        return report

    def _apply_dataset(self, conn, key, path, parsed, operator):
        path = Path(path)
        checksum = file_checksum(path)
        if existing := self.repo.batch_by_checksum(conn, checksum):
            return {
                "batch_id": existing["id"],
                "checksum": checksum,
                "inserted": 0,
                "updated": 0,
                "unchanged": True,
            }
        batch_id = self.repo.start_batch(conn, checksum, operator)
        inserted = updated = 0
        issues = list(parsed.issues)
        handler = {
            "roster": self._apply_roster,
            "tutors": self._apply_tutor,
            "classes": self._apply_class,
        }[key]
        for record in parsed.records:
            added, changed, record_issues = handler(conn, batch_id, record)
            inserted += added
            updated += changed
            issues.extend(record_issues)
        for issue in issues:
            self.repo.add_issue(conn, batch_id, issue)
        self.repo.finish_batch(
            conn,
            batch_id,
            "partial" if issues else "completed",
            {
                "input": parsed.rows,
                "inserted": inserted,
                "updated": updated,
                "rejected": parsed.rejected,
                "issues": len(issues),
            },
        )
        return {
            "batch_id": batch_id,
            "checksum": checksum,
            "inserted": inserted,
            "updated": updated,
            "unchanged": False,
            "apply_issues": issues,
        }

    def _apply_roster(self, conn, batch_id, record):
        if self.repo.upsert_roster(conn, batch_id, record):
            return 1, 0, []
        return 0, 1, []

    def _apply_tutor(self, conn, batch_id, record):
        existing = self.repo.profile_by_source(conn, record["source_id"])
        if existing:
            self.repo.touch_profile_source(conn, batch_id, existing["id"], record)
            profile_id, added, changed = existing["id"], 0, 1
        else:
            profile_id = self.repo.insert_external_profile(conn, batch_id, record)
            added, changed = 1, 0
        issues = []
        for label in record["subjects"]:
            row = self.repo.subject_by_alias(conn, normalize_label(label))
            if row:
                self.repo.link_profile_subject(conn, profile_id, row["id"])
            else:
                issues.append(
                    _issue(
                        record["row_number"],
                        "tutor",
                        "subject",
                        "unmapped_subject",
                        label,
                    )
                )
        for label in record["levels"]:
            row = self.repo.level_by_alias(conn, normalize_label(label))
            if row:
                self.repo.link_profile_level(conn, profile_id, row["id"])
            else:
                issues.append(
                    _issue(
                        record["row_number"], "tutor", "level", "unmapped_level", label
                    )
                )
        for label in record["areas"]:
            area_id = self._area_id(conn, label)
            if area_id:
                self.repo.link_profile_area(conn, profile_id, area_id)
            else:
                issues.append(
                    _issue(
                        record["row_number"], "tutor", "area", "unmapped_area", label
                    )
                )
        return added, changed, issues

    def _apply_class(self, conn, batch_id, record):
        existing = self.repo.class_by_source(conn, record["source_id"])
        if existing:
            self.repo.touch_class_source(conn, batch_id, existing["id"], record)
            class_id, added, changed = existing["id"], 0, 1
        else:
            class_id = self.repo.insert_class(conn, batch_id, record)
            added, changed = 1, 0
        issues = []
        for label in record["subjects"]:
            row = self.repo.subject_by_alias(conn, normalize_label(label))
            if row:
                self.repo.link_class_subject(conn, class_id, row["id"])
            else:
                issues.append(
                    _issue(
                        record["row_number"],
                        "class",
                        "subject",
                        "unmapped_subject",
                        label,
                    )
                )
        for label in record["levels"]:
            row = self.repo.level_by_alias(conn, normalize_label(label))
            if row:
                self.repo.link_class_level(conn, class_id, row["id"])
            else:
                issues.append(
                    _issue(
                        record["row_number"], "class", "level", "unmapped_level", label
                    )
                )
        area_id = self._class_area_id(conn, record["address"])
        if area_id:
            self.repo.set_class_area(conn, class_id, area_id)
        else:
            issues.append(
                _issue(record["row_number"], "class", "area", "unmapped_area")
            )
        return added, changed, issues

    def _class_area_id(self, conn, address):
        parts = [part.strip() for part in (address or "").split(",") if part.strip()]
        for part in reversed(parts):
            found = self._area_id(conn, part)
            if found:
                return found
        return self._area_id(conn, address)

    def _area_id(self, conn, label):
        normalized = normalize_label(label)
        row = self.repo.area_by_alias(conn, normalized)
        if row:
            return row["id"]
        stripped = AREA_PREFIX_RE.sub("", label).strip()
        if stripped != label:
            row = self.repo.area_by_alias(conn, normalize_label(stripped))
            if row:
                return row["id"]
        return None

    # -- rollback (US5) ----------------------------------------------------

    def rollback(self, batch_id, apply=False):
        with self.db() as conn:
            batch = conn.execute(
                "SELECT id,state FROM import_batches WHERE id=%s FOR UPDATE",
                (batch_id,),
            ).fetchone()
            if not batch:
                raise LookupError("batch not found")
            deletable, conflicts = self.repo.rollback_counts(conn, batch_id)
            if apply:
                self.repo.delete_batch_rows(conn, batch_id)
                for entity, count in conflicts.items():
                    if count:
                        self.repo.add_issue(
                            conn,
                            batch_id,
                            _issue(None, entity, "rollback", "rollback_conflict"),
                        )
                self.repo.mark_rolled_back(conn, batch_id)
            return {
                "batch": batch,
                "deletable": deletable,
                "conflicts": conflicts,
                "applied": apply,
            }
