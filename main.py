from contextlib import asynccontextmanager
from fastapi import FastAPI
from database import DB_PATH, initialize_database
from routes.students import router as students_router
from routes.uploads import router as uploads_router
from routes.dashboard import router as dashboard_router
from routes.reports import router as reports_router
from routes.rules import router as rules_router
from routes.analysis import router as analysis_router
from routes.mentoring import router as mentoring_router 
from pathlib import Path
from fastapi.staticfiles import StaticFiles
from routes.pages import router as pages_router

BASE_DIR = Path(__file__).resolve().parent

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database(app.state.db_path)
    yield

def create_app(db_path=DB_PATH):
    app = FastAPI(
        title="AcadPulse API",
        description="Student Academic Support and Performance Analysis System",
        version="1.0.0",
        lifespan=lifespan
    )

    app.state.db_path = db_path
    app.include_router(students_router)
    app.include_router(uploads_router)
    app.include_router(dashboard_router)
    app.include_router(reports_router)
    app.include_router(rules_router)
    app.include_router(analysis_router)
    app.include_router(mentoring_router)

    app.mount(
        "/static",
        StaticFiles(directory=str(BASE_DIR / "static")),
        name="static"
    )

    app.include_router(pages_router)
    
    @app.get("/api/health", tags=["System"])
    def health_check():
        return {
            "status": "ok",
            "application": "AcadPulse",
            "version": "1.0.0"
        }

    return app

app = create_app()
