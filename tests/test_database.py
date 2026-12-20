from database import initialize_database, get_connection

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
