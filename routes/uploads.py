import sqlite3

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Request,
    HTTPException
)

from database import get_all_students, insert_students

from services.data_processor import (
    process_csv,
    CSVImportError,
    MAX_FILE_SIZE
)

router = APIRouter(
    prefix="/api/students",
    tags=["CSV Import"]
)

@router.post("/upload", status_code=201)
def upload_students(
    request: Request,
    file: UploadFile = File(...)
):
    content = file.file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="CSV file exceeds the 2 MB limit."
        )

    db_path = request.app.state.db_path

    existing_ids = {
        student["student_id"]
        for student in get_all_students(db_path)
    }

    try:
        students = process_csv(content, existing_ids)

        insert_students(students, db_path)

    except CSVImportError as error:
        raise HTTPException(
            status_code=error.status_code,
            detail=error.detail
        )

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail={
                "message": "CSV import failed due to a database conflict.",
                "errors": []
            }
        )

    return {
        "message": "Student records imported successfully.",
        "imported_count": len(students)
    }
