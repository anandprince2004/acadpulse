from fastapi import APIRouter, Request

from database import (
    get_all_students,
    get_classification_rules
)

from services.analytics import generate_dashboard

router = APIRouter(
    prefix="/api/dashboard",
    tags=["Dashboard"]
)

@router.get("")
def dashboard_summary(request: Request):
    db_path = request.app.state.db_path

    students = get_all_students(db_path)
    thresholds = get_classification_rules(db_path)

    return generate_dashboard(students, thresholds)
