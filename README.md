# AcadPulse
## Student Academic Support and Performance Analysis System

**Turning Academic Insights into Timely Support.**

Team StackStorm completed this prototype for Problem Statement 4
at the INNOVI 2026 Hackathon.

Use synthetic or anonymized records only. The application runs locally
and does not require a login. Faculty make all academic decisions.

## Team Members

| Name | Responsibility |
|---|---|
| Anand Mohan Shenoy | Backend and Analytics Lead |
| Prince Abraham Nadar | Frontend and UI/UX Lead |

## Overview

AcadPulse is an explainable, rule-based academic decision-support
system designed to help faculty identify students who may benefit
from additional academic support.

The system analyzes attendance, examination marks and assignment
completion to generate support-priority classifications,
explanations and academic support recommendations.

## Features

### Core Features

- Academic analytics dashboard.
- Manual student data entry.
- CSV upload and validation.
- Student records management.
- Search and support-priority filtering.
- Explainable rule-based classification.
- Individual student performance analysis.
- Interactive academic visualizations.

### Additional Features

- Academic support recommendations.
- Student mentoring records management.
- Downloadable CSV reports.
- Configurable classification thresholds.
- What-if academic analysis.
- Persistent SQLite storage.
- Responsive and offline-capable frontend.

## Technology Stack

### Backend

- Python
- FastAPI
- Uvicorn
- Pydantic
- Pandas
- SQLite and sqlite3
- Pytest and httpx2

### Frontend

- HTML5
- CSS3
- JavaScript
- Bootstrap 5
- Bootstrap Icons
- Jinja2
- Chart.js
- JavaScript Fetch API

### Development Tools

- Visual Studio Code
- Git and GitHub
- ChatGPT

## System Architecture

AcadPulse uses FastAPI to serve Jinja2 templates, static
frontend assets and REST API endpoints.

The frontend communicates with the backend using the
JavaScript Fetch API. The backend performs validation,
classification, analytics and database operations.

Classification logic is not duplicated in JavaScript.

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

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

For the exact package versions recorded during development, use
`python -m pip install -r requirements-lock.txt` instead.

## Running the Application

```bash
python -m uvicorn main:app
```

Open the application in a web browser:

http://127.0.0.1:8000/

API documentation:

http://127.0.0.1:8000/docs

Backend health check:

http://127.0.0.1:8000/api/health

The SQLite database is initialized automatically when
the application starts.

Application data is stored locally in `data/acadpulse.db`.

The database is created automatically if it does not exist.
Student records, classification thresholds and mentoring
records persist between application restarts.

The runtime database file is excluded from Git version control.

## Application Pages

| Page | Route |
|---|---|
| Dashboard | `/` |
| Student Records | `/students` |
| Individual Student Analysis | `/students/{student_id}` |
| Data Import | `/import` |
| Reports | `/reports` |
| What-If Analysis | `/simulator` |
| Classification Settings | `/settings` |

Mentoring records are managed within the Individual
Student Analysis page.

## Sample Dataset

Synthetic student records are provided in:

`data/sample_students.csv`

A blank CSV template is provided in:

`data/student_template.csv`

To load the original sample data into an empty database:

1. Open the Data Import page.
2. Select `data/sample_students.csv` or download the sample dataset
   from the page and select the downloaded file.
3. Click **Import Students**.
4. Open the **Dashboard** to review the results.

Each upload accepts up to 1,000 data rows in a UTF-8 CSV file of at
most 2 MiB. See the [CSV import contract](docs/API_CONTRACT.md#csv-import)
for the required columns and validation errors.

Existing student records are not overwritten during import.
CSV imports are atomic: if any record is invalid or contains
a duplicate student identifier, the entire import is rejected.

## Expected Sample Dashboard Results

Using the original dataset and default classification thresholds:

| Indicator | Expected Result |
|---|---:|
| Total Students | 10 |
| Low Support Priority | 3 |
| Moderate Support Priority | 4 |
| High Support Priority | 3 |
| Average Attendance | 74.40% |
| Average Examination Marks | 63.50% |
| Average Assignment Completion | 79.20% |

The expected results assume that the database contains only
the original ten sample student records and that the default
classification thresholds are active.

The dashboard displays percentage values rounded to one
decimal place.

## Offline Support

Bootstrap, Bootstrap Icons and Chart.js are hosted locally
inside the `static/vendor` directory.

Once Python dependencies have been installed, the application
does not require internet access or external paid services
for its core functionality.

The core application interface uses locally hosted frontend
dependencies. The automatically generated Swagger UI
documentation may require internet access for its default
frontend assets.

## Testing

Run the complete backend test suite:

```bash
python -m pytest -v
```

The backend test suite contains 98 automated tests covering
database operations, validation, classification,
recommendations and API functionality.

Frontend functionality is verified through manual workflow,
responsiveness, offline and browser console testing.

## Technical Documentation

- [API Contract](docs/API_CONTRACT.md)
- [Classification Rules](docs/CLASSIFICATION_RULES.md)
- [Team Contributions](docs/CONTRIBUTIONS.md)
- [AI Usage Disclosure](AI_DISCLOSURE.md)

## Limitations

- AcadPulse is a local academic decision-support prototype.
- Classification thresholds are configurable prototype assumptions.
- What-if analysis is rule-based and does not predict future performance.
- Only synthetic or anonymized student data should be used.
- The prototype does not implement authentication or access control.
- The application is intended for local demonstration, not public deployment.
- Final academic decisions remain with faculty.

## Project Status

The team completed the frontend, backend and end-to-end integration
checks. All 98 automated backend tests passed in the team's final run.
The team also prepared application screenshots, a backup demonstration
video and the presentation for judging.
