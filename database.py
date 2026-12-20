import sqlite3
from pathlib import Path
from contextlib import contextmanager

DB_PATH = Path(__file__).resolve().parent / "data" / "acadpulse.db"

@contextmanager
def get_connection(db_path=DB_PATH):
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()

def initialize_database(db_path=DB_PATH):
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)

    with get_connection(db_path) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS students (
                student_id TEXT PRIMARY KEY NOT NULL,

                attendance_percentage REAL NOT NULL
                    CHECK (attendance_percentage BETWEEN 0 AND 100),

                examination_marks REAL NOT NULL
                    CHECK (examination_marks BETWEEN 0 AND 100),

                assignment_completion REAL NOT NULL
                    CHECK (assignment_completion BETWEEN 0 AND 100),

                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

def insert_students(students, db_path=DB_PATH):
    with get_connection(db_path) as connection:
        connection.executemany("""
            INSERT INTO students (
                student_id,
                attendance_percentage,
                examination_marks,
                assignment_completion
            )
            VALUES (
                :student_id,
                :attendance_percentage,
                :examination_marks,
                :assignment_completion
            )
        """, students)

def create_student(student, db_path=DB_PATH):
    insert_students([student], db_path)

def get_all_students(db_path=DB_PATH):
    with get_connection(db_path) as connection:
        rows = connection.execute("""
            SELECT * FROM students
            ORDER BY student_id
        """).fetchall()

        return [dict(row) for row in rows]

def get_student(student_id, db_path=DB_PATH):
    with get_connection(db_path) as connection:
        row = connection.execute("""
            SELECT * FROM students
            WHERE student_id = ?
        """, (student_id,)).fetchone()

        return dict(row) if row else None

def update_student(student_id, student, db_path=DB_PATH):
    with get_connection(db_path) as connection:
        cursor = connection.execute("""
            UPDATE students
            SET attendance_percentage = ?,
                examination_marks = ?,
                assignment_completion = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE student_id = ?
        """, (
            student["attendance_percentage"],
            student["examination_marks"],
            student["assignment_completion"],
            student_id
        ))

        return cursor.rowcount > 0

def delete_student(student_id, db_path=DB_PATH):
    with get_connection(db_path) as connection:
        cursor = connection.execute("""
            DELETE FROM students
            WHERE student_id = ?
        """, (student_id,))

        return cursor.rowcount > 0
