import pytest

from services.recommendations import (
    generate_recommendations,
    RECOMMENDATION_RULES
)

from services.classifier import classify_student

@pytest.mark.parametrize("indicator, score", [
    ("attendance", 1),
    ("attendance", 2),
    ("examination", 1),
    ("examination", 2),
    ("assignment", 1),
    ("assignment", 2)
])

def test_individual_recommendation(indicator, score):
    scores = {
        "attendance": 0,
        "examination": 0,
        "assignment": 0
    }

    scores[indicator] = score

    result = generate_recommendations(scores)

    assert result == [RECOMMENDATION_RULES[indicator][score]]

def test_low_priority_recommendation():
    scores = {
        "attendance": 0,
        "examination": 0,
        "assignment": 0
    }

    assert generate_recommendations(scores) == [
        "Continue routine academic monitoring."
    ]

def test_multiple_recommendations():
    scores = {
        "attendance": 2,
        "examination": 1,
        "assignment": 2
    }

    result = generate_recommendations(scores)

    assert len(result) == 3

def test_classifier_recommendation_integration():
    student = {
        "attendance_percentage": 70,
        "examination_marks": 55,
        "assignment_completion": 85
    }

    result = classify_student(student)

    assert result["support_priority"] == "High"
    assert len(result["recommendations"]) == 2
