import sqlite3
from fastapi import APIRouter, HTTPException, Request, Response

from database import (
    create_student,
    get_all_students,
    get_student,
    update_student,
    delete_student,
    get_classification_rules
)

from schemas import StudentCreate, StudentUpdate, normalize_student_id
from services.classifier import classify_student

router = APIRouter(
    prefix="/api/students",
    tags=["Students"]
)

def analyze_record(student, thresholds=None):
    return {
        "student_id": student["student_id"],
        "attendance_percentage": student["attendance_percentage"],
        "examination_marks": student["examination_marks"],
        "assignment_completion": student["assignment_completion"],
        **classify_student(student, thresholds)
    }

def validate_path_id(student_id):
    try:
        return normalize_student_id(student_id)
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        )

@router.get("")
def list_students(request: Request):
    db_path = request.app.state.db_path

    records = get_all_students(db_path)
    thresholds = get_classification_rules(db_path)

    students = [
        analyze_record(record, thresholds)
        for record in records
    ]

    return {
        "total": len(students),
        "students": students
    }

@router.post("", status_code=201)
def add_student(student: StudentCreate, request: Request):
    data = student.model_dump()

    try:
        create_student(data, request.app.state.db_path)
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Student ID already exists."
        )

    return analyze_record(
        data,
        get_classification_rules(request.app.state.db_path)
    )

@router.get("/{student_id}")
def student_details(student_id: str, request: Request):
    student_id = validate_path_id(student_id)

    student = get_student(
        student_id, request.app.state.db_path
    )

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found."
        )

    return analyze_record(
        student,
        get_classification_rules(request.app.state.db_path)
    )

@router.put("/{student_id}")
def edit_student(
    student_id: str,
    student: StudentUpdate,
    request: Request
):
    student_id = validate_path_id(student_id)
    data = student.model_dump()

    updated = update_student(
        student_id, data, request.app.state.db_path
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Student not found."
        )

    return analyze_record(
        {
            "student_id": student_id,
            **data
        },
        get_classification_rules(request.app.state.db_path)
    )

@router.delete("/{student_id}", status_code=204)
def remove_student(student_id: str, request: Request):
    student_id = validate_path_id(student_id)

    deleted = delete_student(
        student_id, request.app.state.db_path
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Student not found."
        )

    return Response(status_code=204)
