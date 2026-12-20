# AcadPulse
## Student Academic Support and Performance Analysis System

**Turning Academic Insights into Timely Support.**

Developed by Team StackStorm for INNOVI 2026 Hackathon.

## Team Members

| Name | Responsibility |
|---|---|
| Anand Mohan Shenoy | Backend and Analytics |
| Prince Abraham Nadar | Frontend and UI/UX |

## Overview

AcadPulse is an explainable, rule-based academic decision-support
system designed to help faculty identify students who may benefit
from additional academic support.

The system analyzes attendance, examination marks and assignment
completion to generate support-priority classifications,
explanations and academic support recommendations.

## Backend Features

- Manual student data entry
- CSV upload and validation
- Student record management
- Explainable rule-based classification
- Academic support recommendations
- Student mentoring records management
- Dashboard analytics
- Downloadable CSV reports
- Configurable classification thresholds
- What-if academic analysis
- Persistent SQLite storage

## Technology Stack

### Backend

- Python
- FastAPI
- Uvicorn
- Pydantic
- Pandas
- SQLite and sqlite3
- Pytest and httpx2

### Frontend (Agreed Stack)

- HTML5
- CSS3
- JavaScript
- Bootstrap
- Bootstrap Icons
- Jinja2
- Chart.js

## Installation

Clone the repository:

```bash
git clone https://github.com/anandprince2004/acadpulse.git
cd acadpulse
```

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate the virtual environment on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running the Application

```bash
python -m uvicorn main:app
```

API documentation:
http://127.0.0.1:8000/docs

Backend health check:
http://127.0.0.1:8000/api/health

The SQLite database is initialized automatically when the
application starts.

## Sample Dataset

A synthetic dataset is provided in:

data/sample_students.csv

A blank CSV template is provided in:

data/student_template.csv

## Testing

Execute:

```bash
python -m pytest -v
```

The backend test suite contains 98 automated tests covering
database operations, validation, classification,
recommendations and API functionality.

## Technical Documentation

- [API Contract](docs/API_CONTRACT.md)
- [Classification Rules](docs/CLASSIFICATION_RULES.md)
- [Team Contributions](docs/CONTRIBUTIONS.md)
- [AI Usage Disclosure](AI_DISCLOSURE.md)

## Limitations

AcadPulse is a local academic decision-support prototype.

The classification thresholds are configurable prototype
assumptions, not academically validated predictive criteria.

The system must be used with synthetic or anonymized data.
Final academic decisions remain with faculty.

## Development Status

Backend implementation and testing: Completed.

Frontend implementation and end-to-end integration: Pending.
