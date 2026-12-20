from fastapi import APIRouter, Request, Response
from database import get_all_students
from services.report_generator import generate_csv_report

router = APIRouter(
    prefix="/api/reports",
    tags=["Reports"]
)

@router.get("/csv")
def download_csv_report(request: Request):
    students = get_all_students(
        request.app.state.db_path
    )

    csv_content = generate_csv_report(students)

    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={
            "Content-Disposition": (
                'attachment; filename="acadpulse_student_report.csv"'
            )
        }
    )
