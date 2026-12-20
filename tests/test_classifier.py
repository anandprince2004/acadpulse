import pytest
from pydantic import ValidationError
from services.classifier import classify_student

@pytest.mark.parametrize(
    "attendance, marks, assignments, score, priority",
    [
        (95, 85, 95, 0, "Low"),
        (75, 60, 80, 0, "Low"),
        (74.99, 80, 90, 1, "Moderate"),
        (60, 80, 90, 1, "Moderate"),
        (59.99, 80, 90, 2, "Moderate"),
        (90, 40, 90, 1, "Moderate"),
        (90, 39.99, 90, 2, "Moderate"),
        (90, 80, 50, 1, "Moderate"),
        (90, 80, 49.99, 2, "Moderate"),
        (70, 55, 85, 2, "High"),
        (65, 35, 90, 3, "High"),
        (54, 35, 40, 6, "High"),
        (100, 100, 100, 0, "Low"),
        (0, 0, 0, 6, "High")
    ]
)

def test_classification(attendance, marks, assignments,
                        score, priority):

    student = {
        "attendance_percentage": attendance,
        "examination_marks": marks,
        "assignment_completion": assignments
    }

    result = classify_student(student)

    assert result["support_score"] == score
    assert result["support_priority"] == priority

def test_classification_details():
    student = {
        "attendance_percentage": 54,
        "examination_marks": 35,
        "assignment_completion": 40
    }

    result = classify_student(student)

    assert result["indicator_scores"] == {
        "attendance": 2,
        "examination": 2,
        "assignment": 2
    }

    assert result["concern_count"] == 3
    assert len(result["reasons"]) == 3
    assert result["classification_reason"]

def test_invalid_classification_input():
    student = {
        "attendance_percentage": 110,
        "examination_marks": 85,
        "assignment_completion": 95
    }

    with pytest.raises(ValidationError):
        classify_student(student)
