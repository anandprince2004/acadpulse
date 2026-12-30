<p align="center">
  <img src="acadpulse.png" width="76" alt="AcadPulse logo">
</p>

<h1 align="center">AcadPulse</h1>

<p align="center"><strong>Student Academic Support and Performance Analysis System</strong></p>

<p align="center">
  <a href="https://drive.google.com/file/d/1Q3oBIfNN1soJoybdMbObPXBiTCbuC8bV/view?usp=drive_link"><strong>Watch the demo</strong></a> &nbsp; · &nbsp;
  <a href="#how-it-works">How it works</a> &nbsp; · &nbsp;
  <a href="#getting-started">Getting started</a> &nbsp; · &nbsp;
  <a href="#resources">Resources</a>
</p>

AcadPulse helps faculty decide which students to check in with first. It brings attendance, exam marks and assignment completion into one dashboard, explains each support priority and keeps a record of mentoring follow-ups.

<p align="center">
  <a href="https://drive.google.com/file/d/1Q3oBIfNN1soJoybdMbObPXBiTCbuC8bV/view?usp=drive_link">
    <img src="assets/demo.png" alt="Click to Watch" width="100%">
  </a>
</p>

## How It Works

Two students can have the same support score and different priorities. These examples use the [sample dataset](data/sample_students.csv) and default thresholds.

| Student | Indicators raising concern | Score | Priority |
|---|---|---|---|
| STU009 | Attendance of 59.99% | 2/6 | Moderate |
| STU010 | Attendance of 70% and exam marks of 55% | 2/6 | High |

One severe concern contributes two points. Two separate concerns also contribute two points here, but trigger High priority. Faculty decide how to follow up.

> **Local use only.** AcadPulse has no authentication or access controls. Keep it on your own computer and use synthetic or anonymized data, including in mentoring notes.

## Key Features

* **Student records** — Add or edit individual records, search by student ID and filter by support priority.
* **CSV import** — Validate the entire file before saving. An invalid row or duplicate ID stops the import and leaves existing records intact.
* **Academic dashboard** — Compare class averages, support priorities and the number of students with concerns in each area.
* **Explainable scoring** — Review the thresholds, individual scores and reasons behind each Low, Moderate or High priority.
* **What-if analysis** — Try different percentages without changing a saved record.
* **Mentoring and reports** — Review suggested actions, track follow-ups and download a CSV report of academic results.

## Technologies

| Area | Tools |
|---|---|
| Frontend | HTML, CSS, JavaScript, Jinja2, Bootstrap 5 and Bootstrap Icons |
| Visualization | Chart.js |
| API | Python, FastAPI, Uvicorn and Pydantic |
| Import and storage | pandas and SQLite |
| Testing | pytest and httpx2 |

## Getting Started

### Prerequisites

Install Git and Python. The team used Python 3.13.7 during development. SQLite comes with standard Python installations. No separate database server or API key is required.

### Installation

Clone the repository and create a virtual environment. Use `python3` if that is how your system launches Python 3.

```bash
git clone https://github.com/anandprince2004/acadpulse.git
cd acadpulse
python -m venv .venv
```

Activate the environment in **Windows PowerShell**.

```powershell
.\.venv\Scripts\Activate.ps1
```

On **macOS or Linux**, use the following command in Bash or Zsh.

```bash
source .venv/bin/activate
```

Install the dependencies from [requirements.txt](requirements.txt).

```bash
python -m pip install -r requirements.txt
```

### Start the application

```bash
python -m uvicorn main:app
```

Open the [dashboard](http://127.0.0.1:8000/). On first launch, AcadPulse creates `data/acadpulse.db`. Student records, mentoring history and thresholds persist across restarts.

For the versions used during development, substitute [requirements-lock.txt](requirements-lock.txt) for `requirements.txt` in the install command. The main interface works offline after installation. The interactive API documentation may need internet access to load its assets.

## Verification

1. Start with an empty student list and the default thresholds. Open [Data Import](http://127.0.0.1:8000/import), select [sample_students.csv](data/sample_students.csv) and click **Import Students**.
2. Check the dashboard against the results below.
3. In [Student Records](http://127.0.0.1:8000/students), compare **STU009** and **STU010**. Both score 2 out of 6. STU009 has one severe attendance concern (Moderate priority). STU010 falls short in both attendance and exams (High priority).
4. In [What-If Analysis](http://127.0.0.1:8000/simulator), load **STU010** and raise exam marks from 55% to 60%. Run the simulation. Only attendance still raises a concern, so the simulated priority drops to Moderate. The saved record stays High.

| Students | Low | Moderate | High |
|---:|---:|---:|---:|
| 10 | 3 | 4 | 3 |

The class averages are **74.4% attendance**, **63.5% exam marks** and **79.2% assignment completion**.

For your own synthetic records, use the [blank CSV template](data/student_template.csv). Each UTF-8 file can contain up to 1,000 data rows and must fit within 2 MiB. See the [import rules](docs/API_CONTRACT.md#csv-import) for field names and validation errors.

### Backend tests

Run the backend tests from the repository root with the virtual environment active.

```bash
python -m pytest -v
```

## Resources

* [Watch the demo](https://drive.google.com/file/d/1Q3oBIfNN1soJoybdMbObPXBiTCbuC8bV/view?usp=drive_link)
* [Classification rules](docs/CLASSIFICATION_RULES.md) — Default thresholds, worked examples and limitations
* [API contract](docs/API_CONTRACT.md) — Endpoints, request bodies, responses and errors
* [Interactive API](http://127.0.0.1:8000/docs) and [health check](http://127.0.0.1:8000/api/health) — Available while the server is running
* [Development and AI disclosure](AI_DISCLOSURE.md) — How the team used and reviewed AI assistance

## Contributors

| Contributor | GitHub |
|---|---|
| Anand Mohan Shenoy | [@anandshenoy29](https://github.com/anandshenoy29) |
| Prince Abraham Nadar | [@princenadar02](https://github.com/princenadar02) |

Team StackStorm built AcadPulse at INNOVI 2026. Anand led backend development and analytics. Prince led frontend development and UI/UX. [See each contributor’s work](docs/CONTRIBUTIONS.md).
