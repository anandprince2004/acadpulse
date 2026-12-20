from db.connection import DB_PATH, get_connection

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
