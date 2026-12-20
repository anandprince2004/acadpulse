import pytest
from pydantic import ValidationError
from schemas import StudentCreate, StudentUpdate

VALID_STUDENT = {
    "student_id": "STU001",
    "attendance_percentage": 92,
    "examination_marks": 85,
    "assignment_completion": 95
}

def test_valid_student():
    student = StudentCreate(**VALID_STUDENT)

    assert student.student_id == "STU001"
    assert student.attendance_percentage == 92

def test_student_id_normalization():
    data = {**VALID_STUDENT, "student_id": "  stu001  "}
    student = StudentCreate(**data)

    assert student.student_id == "STU001"

def test_valid_percentage_boundaries():
    student = StudentCreate(
        student_id="STU001",
        attendance_percentage=0,
        examination_marks=100,
        assignment_completion=75.5
    )

    assert student.attendance_percentage == 0
    assert student.examination_marks == 100
    assert student.assignment_completion == 75.5

@pytest.mark.parametrize("value", [
    -1,
    101,
    float("nan"),
    float("inf"),
    "abc",
    None,
    True,
    "75"
])

def test_invalid_percentage(value):
    data = {**VALID_STUDENT, "attendance_percentage": value}

    with pytest.raises(ValidationError):
        StudentCreate(**data)

@pytest.mark.parametrize("student_id", [
    "",
    "STU 001",
    "A" * 31,
    "STU@001"
])

def test_invalid_student_id(student_id):
    data = {**VALID_STUDENT, "student_id": student_id}

    with pytest.raises(ValidationError):
        StudentCreate(**data)

def test_missing_field():
    data = VALID_STUDENT.copy()
    del data["examination_marks"]

    with pytest.raises(ValidationError):
        StudentCreate(**data)

def test_student_update():
    student = StudentUpdate(
        attendance_percentage=95,
        examination_marks=88,
        assignment_completion=100
    )

    assert student.examination_marks == 88

def test_student_id_cannot_be_updated():
    with pytest.raises(ValidationError):
        StudentUpdate(**VALID_STUDENT)
