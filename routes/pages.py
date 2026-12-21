from pathlib import Path
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
from services.classifier import RULES

router = APIRouter(include_in_schema=False)

BASE_DIR = Path(__file__).resolve().parents[1]

templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)

@router.get("/", response_class=HTMLResponse)
def dashboard_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={"page_title": "Dashboard"}
    )

@router.get("/students", response_class=HTMLResponse)
def students_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="students.html",
        context={"page_title": "Student Records"}
    )

@router.get("/import", response_class=HTMLResponse)
def import_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="import.html",
        context={"page_title": "Data Import"}
    )


@router.get("/import/template")
def download_student_template():
    return FileResponse(
        path=BASE_DIR / "data" / "student_template.csv",
        filename="student_template.csv",
        media_type="text/csv"
    )


@router.get("/import/sample")
def download_sample_students():
    return FileResponse(
        path=BASE_DIR / "data" / "sample_students.csv",
        filename="sample_students.csv",
        media_type="text/csv"
    )

@router.get("/students/{student_id}", response_class=HTMLResponse)
def student_details_page(request: Request, student_id: str):
    return templates.TemplateResponse(
        request=request,
        name="student_details.html",
        context={
            "page_title": "Student Analysis",
            "student_id": student_id
        }
    )

@router.get("/reports", response_class=HTMLResponse)
def reports_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="reports.html",
        context={"page_title": "Reports"}
    )

@router.get("/settings", response_class=HTMLResponse)
def settings_page(request: Request):

    default_rules = {
        indicator: {
            "preferred_threshold": rule["preferred"],
            "severe_threshold": rule["severe"]
        }
        for indicator, rule in RULES.items()
    }

    return templates.TemplateResponse(
        request=request,
        name="settings.html",
        context={
            "page_title": "Classification Settings",
            "default_rules": default_rules
        }
    )

@router.get("/simulator", response_class=HTMLResponse)
def simulator_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="simulator.html",
        context={"page_title": "What-If Analysis"}
    )
