from contextlib import asynccontextmanager
from fastapi import FastAPI
from database import initialize_database

@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield

app = FastAPI(
    title="AcadPulse API",
    description="Student Academic Support and Performance Analysis System",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/api/health", tags=["System"])
def health_check():
    return {
        "status": "ok",
        "application": "AcadPulse",
        "version": "1.0.0"
    }
