SAMPLE_STUDENT = {
    "student_id": "STU001",
    "attendance_percentage": 70,
    "examination_marks": 55,
    "assignment_completion": 85
}

CSV_HEADER = (
    "student_id,attendance_percentage,"
    "examination_marks,assignment_completion\n"
)

def upload_csv(client, content):
    if isinstance(content, str):
        content = content.encode("utf-8")

    return client.post(
        "/api/students/upload",
        files={
            "file": (
                "students.csv",
                content,
                "text/csv"
            )
        }
    )

DEFAULT_RULES = {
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
