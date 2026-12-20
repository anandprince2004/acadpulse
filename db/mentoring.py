from db.connection import DB_PATH, get_connection

def create_mentoring_record(student_id, record, db_path=DB_PATH):
    with get_connection(db_path) as connection:
        cursor = connection.execute("""
            INSERT INTO mentoring_records (
                student_id,
                support_action,
                notes,
                status
            )
            VALUES (?, ?, ?, ?)
        """, (
            student_id,
            record["support_action"],
            record.get("notes", ""),
            record.get("status", "Planned")
        ))

        return cursor.lastrowid

def get_mentoring_records(student_id, db_path=DB_PATH):
    with get_connection(db_path) as connection:
        rows = connection.execute("""
            SELECT * FROM mentoring_records
            WHERE student_id = ?
            ORDER BY mentoring_id DESC
        """, (student_id,)).fetchall()

        return [dict(row) for row in rows]

def get_mentoring_record(student_id, mentoring_id, db_path=DB_PATH):
    with get_connection(db_path) as connection:
        row = connection.execute("""
            SELECT * FROM mentoring_records
            WHERE student_id = ?
              AND mentoring_id = ?
        """, (student_id, mentoring_id)).fetchone()

        return dict(row) if row else None

def update_mentoring_record(
    student_id, mentoring_id, record, db_path=DB_PATH
):
    with get_connection(db_path) as connection:
        cursor = connection.execute("""
            UPDATE mentoring_records
            SET support_action = ?,
                notes = ?,
                status = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE student_id = ?
              AND mentoring_id = ?
        """, (
            record["support_action"],
            record["notes"],
            record["status"],
            student_id,
            mentoring_id
        ))

        return cursor.rowcount > 0

def delete_mentoring_record(
    student_id, mentoring_id, db_path=DB_PATH
):
    with get_connection(db_path) as connection:
        cursor = connection.execute("""
            DELETE FROM mentoring_records
            WHERE student_id = ?
              AND mentoring_id = ?
        """, (student_id, mentoring_id))

        return cursor.rowcount > 0
