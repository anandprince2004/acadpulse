import sqlite3
import pytest

from database import (
    create_student,
    delete_student,
    create_mentoring_record,
    get_mentoring_records,
    get_mentoring_record,
    update_mentoring_record,
    delete_mentoring_record
)

from tests.api_helpers import SAMPLE_STUDENT

SAMPLE_MENTORING = {
    "support_action": "Arrange remedial instruction.",
    "notes": "Review academic difficulties with the student.",
    "status": "Planned"
}

def test_mentoring_crud(db_path):
    create_student(SAMPLE_STUDENT, db_path)

    mentoring_id = create_mentoring_record(
        "STU001", SAMPLE_MENTORING, db_path
    )

    record = get_mentoring_record(
        "STU001", mentoring_id, db_path
    )

    assert record["status"] == "Planned"
    assert len(get_mentoring_records("STU001", db_path)) == 1

    updated_record = {
        **SAMPLE_MENTORING,
        "status": "Completed"
    }

    assert update_mentoring_record(
        "STU001", mentoring_id, updated_record, db_path
    )

    record = get_mentoring_record(
        "STU001", mentoring_id, db_path
    )

    assert record["status"] == "Completed"

    assert delete_mentoring_record(
        "STU001", mentoring_id, db_path
    )

    assert get_mentoring_records("STU001", db_path) == []

def test_mentoring_invalid_student(db_path):
    with pytest.raises(sqlite3.IntegrityError):
        create_mentoring_record(
            "STU999", SAMPLE_MENTORING, db_path
        )

def test_invalid_mentoring_status(db_path):
    create_student(SAMPLE_STUDENT, db_path)

    invalid_record = {
        **SAMPLE_MENTORING,
        "status": "Unknown"
    }

    with pytest.raises(sqlite3.IntegrityError):
        create_mentoring_record(
            "STU001", invalid_record, db_path
        )

    assert get_mentoring_records("STU001", db_path) == []

def test_mentoring_cascade_delete(db_path):
    create_student(SAMPLE_STUDENT, db_path)

    create_mentoring_record(
        "STU001", SAMPLE_MENTORING, db_path
    )

    assert delete_student("STU001", db_path)

    assert get_mentoring_records("STU001", db_path) == []

def test_mentoring_student_association(db_path):
    create_student(SAMPLE_STUDENT, db_path)

    create_student({
        **SAMPLE_STUDENT,
        "student_id": "STU002"
    }, db_path)

    mentoring_id = create_mentoring_record(
        "STU001", SAMPLE_MENTORING, db_path
    )

    assert get_mentoring_record(
        "STU002", mentoring_id, db_path
    ) is None

    assert not delete_mentoring_record(
        "STU002", mentoring_id, db_path
    )
