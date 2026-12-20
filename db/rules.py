from db.connection import DB_PATH, get_connection

def get_classification_rules(db_path=DB_PATH):
    with get_connection(db_path) as connection:
        rows = connection.execute("""
            SELECT indicator,
                   preferred_threshold,
                   severe_threshold
            FROM classification_rules
        """).fetchall()

        return {
            row["indicator"]: {
                "preferred_threshold": row["preferred_threshold"],
                "severe_threshold": row["severe_threshold"]
            }
            for row in rows
        }

def update_classification_rules(rules, db_path=DB_PATH):
    with get_connection(db_path) as connection:
        connection.executemany("""
            UPDATE classification_rules
            SET preferred_threshold = ?,
                severe_threshold = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE indicator = ?
        """, [
            (
                thresholds["preferred_threshold"],
                thresholds["severe_threshold"],
                indicator
            )
            for indicator, thresholds in rules.items()
        ])
