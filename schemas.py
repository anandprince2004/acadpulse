import re
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, field_validator

Percentage = Annotated[
    float,
    Field(ge=0, le=100, allow_inf_nan=False, strict=True)
]

def normalize_student_id(value: str) -> str:
    value = value.strip()

    if not re.fullmatch(r"[A-Za-z0-9_-]{1,30}", value):
        raise ValueError(
            "Student ID must contain 1 to 30 letters, "
            "digits, hyphens or underscores."
        )

    return value.upper()

class StudentUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    attendance_percentage: Percentage
    examination_marks: Percentage
    assignment_completion: Percentage

class StudentCreate(StudentUpdate):
    student_id: str

    @field_validator("student_id")
    @classmethod
    def validate_student_id(cls, value: str) -> str:
        return normalize_student_id(value)
