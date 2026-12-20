from schemas import StudentUpdate
from services.recommendations import generate_recommendations

RULES = {
    "attendance": {
        "field": "attendance_percentage",
        "label": "Attendance",
        "preferred": 75,
        "severe": 60
    },
    "examination": {
        "field": "examination_marks",
        "label": "Examination marks",
        "preferred": 60,
        "severe": 40
    },
    "assignment": {
        "field": "assignment_completion",
        "label": "Assignment completion",
        "preferred": 80,
        "severe": 50
    }
}

def calculate_indicator_score(value, preferred, severe):
    if value >= preferred:
        return 0
    elif value >= severe:
        return 1
    else:
        return 2

def classify_student(student, thresholds=None):
    validated = StudentUpdate(
        attendance_percentage=student.get("attendance_percentage"),
        examination_marks=student.get("examination_marks"),
        assignment_completion=student.get("assignment_completion")
    ).model_dump()

    indicator_scores = {}
    reasons = []

    for indicator, rule in RULES.items():
        value = validated[rule["field"]]
        display_value = str(value).removesuffix(".0")

        if thresholds is None:
            preferred = rule["preferred"]
            severe = rule["severe"]
        else:
            preferred = thresholds[indicator]["preferred_threshold"]
            severe = thresholds[indicator]["severe_threshold"]
        
        label = rule["label"]

        score = calculate_indicator_score(
            value, preferred, severe
        )

        indicator_scores[indicator] = score

        if score == 0:
            reason = (
                f"{label} of {display_value}% meets "
                f"the preferred threshold of {preferred}%."
            )
        elif score == 1:
            reason = (
                f"{label} of {display_value}% is below "
                f"the preferred threshold of {preferred}%."
            )
        else:
            reason = (
                f"{label} of {display_value}% is below "
                f"the severe-concern threshold of {severe}%."
            )

        reasons.append(reason)

    support_score = sum(indicator_scores.values())

    concern_count = sum(
        score > 0 for score in indicator_scores.values()
    )

    if support_score == 0:
        support_priority = "Low"
        classification_reason = (
            "All academic indicators meet their preferred thresholds."
        )

    elif support_score >= 3 or concern_count >= 2:
        support_priority = "High"
        classification_reason = (
            f"{concern_count} academic indicators raise concerns, "
            "resulting in high support priority."
        )

    else:
        support_priority = "Moderate"
        classification_reason = (
            "One academic indicator raises a concern, "
            "resulting in moderate support priority."
        )

    return {
        "indicator_scores": indicator_scores,
        "support_score": support_score,
        "concern_count": concern_count,
        "support_priority": support_priority,
        "reasons": reasons,
        "classification_reason": classification_reason,
        "recommendations": generate_recommendations(indicator_scores)
    }
