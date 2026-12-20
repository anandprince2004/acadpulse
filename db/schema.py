from pathlib import Path
from services.classifier import RULES
from db.connection import DB_PATH, get_connection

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

        connection.execute("""
            CREATE TABLE IF NOT EXISTS classification_rules (
                indicator TEXT PRIMARY KEY NOT NULL,

                preferred_threshold REAL NOT NULL
                    CHECK (preferred_threshold BETWEEN 0 AND 100),

                severe_threshold REAL NOT NULL
                    CHECK (severe_threshold BETWEEN 0 AND 100),

                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                CHECK (severe_threshold < preferred_threshold)
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS mentoring_records (
                mentoring_id INTEGER PRIMARY KEY AUTOINCREMENT,

                student_id TEXT NOT NULL,

                support_action TEXT NOT NULL
                    CHECK (length(trim(support_action)) > 0),

                notes TEXT NOT NULL DEFAULT '',

                status TEXT NOT NULL DEFAULT 'Planned'
                    CHECK (status IN (
                        'Planned',
                        'In Progress',
                        'Completed'
                    )),

                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                FOREIGN KEY (student_id)
                    REFERENCES students(student_id)
                    ON DELETE CASCADE
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_mentoring_student_id
            ON mentoring_records(student_id)
        """)

        connection.executemany("""
            INSERT OR IGNORE INTO classification_rules (
                indicator,
                preferred_threshold,
                severe_threshold
            )
            VALUES (?, ?, ?)
        """, [
            (
                indicator,
                rule["preferred"],
                rule["severe"]
            )
            for indicator, rule in RULES.items()
        ])
