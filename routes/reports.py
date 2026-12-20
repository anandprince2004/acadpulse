from fastapi import APIRouter, Request, Response
from database import get_all_students, get_classification_rules
from services.report_generator import generate_csv_report
router = APIRouter(
    prefix="/api/reports",
    tags=["Reports"]
)

@router.get("/csv")
def download_csv_report(request: Request):
    db_path = request.app.state.db_path

    students = get_all_students(db_path)
    thresholds = get_classification_rules(db_path)
    csv_content = generate_csv_report(students, thresholds)

    return Response(
        content=csv_content,
        media_type="text/csv",
        headers={
            "Content-Disposition": (
                'attachment; filename="acadpulse_student_report.csv"'
            )
        }
    )
