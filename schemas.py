import re
from typing import Annotated
from pydantic import BaseModel, ConfigDict, Field, field_validator
from pydantic import model_validator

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

class RuleThresholds(BaseModel):
    model_config = ConfigDict(extra="forbid")

    preferred_threshold: Percentage
    severe_threshold: Percentage

    @model_validator(mode="after")
    def validate_thresholds(self):
        if self.severe_threshold >= self.preferred_threshold:
            raise ValueError(
                "Severe threshold must be lower than the preferred threshold."
            )

        return self

class ClassificationRules(BaseModel):
    model_config = ConfigDict(extra="forbid")

    attendance: RuleThresholds
    examination: RuleThresholds
    assignment: RuleThresholds
