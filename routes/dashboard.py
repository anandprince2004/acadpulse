from fastapi import APIRouter, Request
from database import get_all_students
from services.analytics import generate_dashboard

router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"]
)

@router.get("")
def dashboard_summary(request: Request):
    students = get_all_students(
        request.app.state.db_path
    )

    return generate_dashboard(students)
