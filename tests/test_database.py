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
    delete_student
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
