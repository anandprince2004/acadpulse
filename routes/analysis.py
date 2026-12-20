from fastapi import APIRouter, Request
from schemas import StudentCreate
from database import get_classification_rules
from routes.students import analyze_record

router = APIRouter(
    prefix="/api/analyze",
    tags=["What-if Analysis"]
)

@router.post("")
def simulate_analysis(student: StudentCreate, request: Request):
    thresholds = get_classification_rules(
        request.app.state.db_path
    )

    return analyze_record(
        student.model_dump(),
        thresholds
    )
