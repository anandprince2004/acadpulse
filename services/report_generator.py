import pandas as pd
from services.classifier import classify_student

REPORT_COLUMNS = [
    "student_id",
    "attendance_percentage",
    "examination_marks",
    "assignment_completion",
    "attendance_score",
    "examination_score",
    "assignment_score",
    "support_score",
    "concern_count",
    "support_priority",
    "reasons",
    "classification_reason",
    "recommendations"
]

def generate_csv_report(students, thresholds=None):
    records = []

    for student in students:
        analysis = classify_student(student, thresholds)

        records.append({
            "student_id": student["student_id"],
            "attendance_percentage": student["attendance_percentage"],
            "examination_marks": student["examination_marks"],
            "assignment_completion": student["assignment_completion"],
            "attendance_score": analysis["indicator_scores"]["attendance"],
            "examination_score": analysis["indicator_scores"]["examination"],
            "assignment_score": analysis["indicator_scores"]["assignment"],
            "support_score": analysis["support_score"],
            "concern_count": analysis["concern_count"],
            "support_priority": analysis["support_priority"],
            "reasons": " | ".join(analysis["reasons"]),
            "classification_reason": analysis["classification_reason"],
            "recommendations": " | ".join(analysis["recommendations"])
        })

    dataframe = pd.DataFrame(
        records,
        columns=REPORT_COLUMNS
    )

    return dataframe.to_csv(index=False)
