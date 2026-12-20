from math import fsum
from services.classifier import classify_student

def generate_dashboard(students, thresholds=None):
    total_students = len(students)

    priority_counts = {
        "Low": 0,
        "Moderate": 0,
        "High": 0
    }

    indicator_concerns = {
        "attendance": 0,
        "examination": 0,
        "assignment": 0
    }

    for student in students:
        analysis = classify_student(student, thresholds)

        priority = analysis["support_priority"]
        priority_counts[priority] += 1

        for indicator, score in analysis["indicator_scores"].items():
            if score > 0:
                indicator_concerns[indicator] += 1

    fields = [
        "attendance_percentage",
        "examination_marks",
        "assignment_completion"
    ]

    averages = {
        field: (
            round(
                fsum(student[field] for student in students)
                / total_students,
                3
            )
            if total_students > 0
            else None
        )
        for field in fields
    }

    return {
        "total_students": total_students,
        "priority_counts": priority_counts,
        "averages": averages,
        "indicator_concerns": indicator_concerns
    }
