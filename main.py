from fastapi import FastAPI

app = FastAPI(
    title="AcadPulse API",
    description="Student Academic Support and Performance Analysis System",
    version="1.0.0"
)

@app.get("/api/health", tags=["System"])
def health_check():
    return {
        "status": "ok",
        "application": "AcadPulse",
        "version": "1.0.0"
    }
