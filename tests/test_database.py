import sqlite3
import pytest

from database import (
    initialize_database,
    get_connection,
    create_student,
    insert_students,
    get_all_students,
    get_student,
    update_student,
    delete_student,
    get_classification_rules,
    update_classification_rules
)

def test_database_initialization(tmp_path):
    db_path = tmp_path / "test.db"

    initialize_database(db_path)

    assert db_path.exists()

    with get_connection(db_path) as connection:
        columns = connection.execute(
            "PRAGMA table_info(students)"
        ).fetchall()

        column_names = [column["name"] for column in columns]

    assert column_names == [
        "student_id",
        "attendance_percentage",
        "examination_marks",
        "assignment_completion",
        "created_at",
        "updated_at"
    ]

SAMPLE_STUDENT = {
    "student_id": "STU001",
    "attendance_percentage": 92,
    "examination_marks": 85,
    "assignment_completion": 95
}

@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "test.db"
    initialize_database(path)
    return path

def test_student_crud(db_path):
    create_student(SAMPLE_STUDENT, db_path)

    student = get_student("STU001", db_path)
    assert student["attendance_percentage"] == 92
    assert len(get_all_students(db_path)) == 1

    updated_student = {
        "attendance_percentage": 95,
        "examination_marks": 88,
        "assignment_completion": 100
    }

    assert update_student("STU001", updated_student, db_path)
    assert get_student("STU001", db_path)["examination_marks"] == 88

    assert delete_student("STU001", db_path)
    assert get_student("STU001", db_path) is None
    assert get_all_students(db_path) == []

def test_duplicate_student(db_path):
    create_student(SAMPLE_STUDENT, db_path)

    with pytest.raises(sqlite3.IntegrityError):
        create_student(SAMPLE_STUDENT, db_path)

    assert len(get_all_students(db_path)) == 1

def test_bulk_insert_rollback(db_path):
    students = [
        SAMPLE_STUDENT,
        SAMPLE_STUDENT
    ]

    with pytest.raises(sqlite3.IntegrityError):
        insert_students(students, db_path)

    assert get_all_students(db_path) == []

def test_default_classification_rules(db_path):
    rules = get_classification_rules(db_path)

    assert rules == {
        "attendance": {
            "preferred_threshold": 75,
            "severe_threshold": 60
        },
        "examination": {
            "preferred_threshold": 60,
            "severe_threshold": 40
        },
        "assignment": {
            "preferred_threshold": 80,
            "severe_threshold": 50
        }
    }

def test_rule_update_persistence(db_path):
    rules = {
        "attendance": {
            "preferred_threshold": 80,
            "severe_threshold": 65
        }
    }

    update_classification_rules(rules, db_path)

    initialize_database(db_path)

    updated = get_classification_rules(db_path)

    assert updated["attendance"] == rules["attendance"]

def test_invalid_rule_update_rollback(db_path):
    original_rules = get_classification_rules(db_path)

    invalid_rules = {
        "attendance": {
            "preferred_threshold": 85,
            "severe_threshold": 65
        },
        "examination": {
            "preferred_threshold": 40,
            "severe_threshold": 60
        }
    }

    with pytest.raises(sqlite3.IntegrityError):
        update_classification_rules(invalid_rules, db_path)

    assert get_classification_rules(db_path) == original_rules
