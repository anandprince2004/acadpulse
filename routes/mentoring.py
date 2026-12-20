import sqlite3
from typing import Annotated

from fastapi import (
    APIRouter,
    HTTPException,
    Request,
    Response,
    Path
)

from database import (
    get_student,
    create_mentoring_record,
    get_mentoring_records,
    get_mentoring_record,
    update_mentoring_record,
    delete_mentoring_record
)

from schemas import MentoringCreate, MentoringUpdate
from routes.students import validate_path_id

router = APIRouter(
    prefix="/api/students/{student_id}/mentoring",
    tags=["Mentoring"]
)

MentoringID = Annotated[int, Path(gt=0, le=2**63 - 1)]

def require_student(student_id, db_path):
    student_id = validate_path_id(student_id)

    if get_student(student_id, db_path) is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found."
        )

    return student_id

def require_mentoring_record(student_id, mentoring_id, db_path):
    record = get_mentoring_record(
        student_id, mentoring_id, db_path
    )

    if record is None:
        raise HTTPException(
            status_code=404,
            detail="Mentoring record not found."
        )

    return record

@router.get("")
def list_mentoring(student_id: str, request: Request):
    db_path = request.app.state.db_path
    student_id = require_student(student_id, db_path)

    records = get_mentoring_records(student_id, db_path)

    return {
        "total": len(records),
        "records": records
    }

@router.post("", status_code=201)
def add_mentoring(
    student_id: str,
    mentoring: MentoringCreate,
    request: Request
):
    db_path = request.app.state.db_path
    student_id = require_student(student_id, db_path)

    try:
        mentoring_id = create_mentoring_record(
            student_id,
            mentoring.model_dump(),
            db_path
        )
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Unable to create mentoring record."
        )

    return require_mentoring_record(
        student_id, mentoring_id, db_path
    )

@router.get("/{mentoring_id}")
def mentoring_details(
    student_id: str,
    mentoring_id: MentoringID,
    request: Request
):
    db_path = request.app.state.db_path
    student_id = require_student(student_id, db_path)

    return require_mentoring_record(
        student_id, mentoring_id, db_path
    )

@router.put("/{mentoring_id}")
def edit_mentoring(
    student_id: str,
    mentoring_id: MentoringID,
    mentoring: MentoringUpdate,
    request: Request
):
    db_path = request.app.state.db_path
    student_id = require_student(student_id, db_path)

    updated = update_mentoring_record(
        student_id,
        mentoring_id,
        mentoring.model_dump(),
        db_path
    )

    if not updated:
        raise HTTPException(
            status_code=404,
            detail="Mentoring record not found."
        )

    return require_mentoring_record(
        student_id, mentoring_id, db_path
    )

@router.delete("/{mentoring_id}", status_code=204)
def remove_mentoring(
    student_id: str,
    mentoring_id: MentoringID,
    request: Request
):
    db_path = request.app.state.db_path
    student_id = require_student(student_id, db_path)

    deleted = delete_mentoring_record(
        student_id, mentoring_id, db_path
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Mentoring record not found."
        )

    return Response(status_code=204)
