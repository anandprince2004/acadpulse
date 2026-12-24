# 🎓 AcadPulse - Student Academic Support and Performance Analysis System

AcadPulse helps faculty decide which students to check in with first. It brings attendance, exam marks and assignment completion into one dashboard, explains each support priority and keeps a record of mentoring follow-ups.

## 📖 Overview

A student who scores 85% in exams might still attend fewer than 60% of classes. If a faculty member looks only at marks, they could miss a reason to reach out.

AcadPulse checks all three indicators against configurable thresholds. Faculty can see which values raised concerns, explore possible changes and decide what support to offer. The same Python rules drive the dashboard, reports and what-if analysis.

> **Local use only.** AcadPulse has no authentication or access controls. Keep it on your own computer and use synthetic or anonymized data, including in mentoring notes.

## ✨ Key Features

* **Student records** — Add or edit individual records, search by student ID and filter by support priority.
* **CSV import** — Validate the entire file before saving. An invalid row or duplicate ID stops the import and leaves existing records intact.
* **Academic dashboard** — Compare class averages, support priorities and the number of students with concerns in each area.
* **Explainable scoring** — Review the thresholds, individual scores and reasons behind each Low, Moderate or High priority.
* **What-if analysis** — Try different percentages without changing a saved record.
* **Mentoring and reports** — Review suggested actions, track follow-ups and download a CSV report of academic results.

## 🛠️ Technologies

* **Frontend** — HTML, CSS, JavaScript, Jinja2, Bootstrap 5 and Bootstrap Icons
* **Visualization** — Chart.js
* **Backend** — Python, FastAPI, Uvicorn and Pydantic
* **CSV processing and storage** — pandas and SQLite via Python’s `sqlite3` module
* **Testing** — pytest and httpx2

## 📝 Prerequisites

Install Git and Python. The team used Python 3.13.7 during development. SQLite comes with standard Python installations. No separate database server or API key is required.

## 🚀 Getting Started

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

Install the dependencies and start the local server.

```bash
python -m pip install -r requirements.txt
python -m uvicorn main:app
```

Open the [dashboard](http://127.0.0.1:8000/). On first launch, AcadPulse creates `data/acadpulse.db`. Student records, mentoring history and thresholds persist across restarts.

For the versions used during development, substitute [requirements-lock.txt](requirements-lock.txt) for `requirements.txt` in the install command. The main interface works offline after installation. The interactive API documentation may need internet access to load its assets.

## 📊 Try the Sample Dataset

1. Start with an empty student list and the default thresholds. Open [Data Import](http://127.0.0.1:8000/import), select [sample_students.csv](data/sample_students.csv) and click **Import Students**.
2. Check the dashboard against the results below.
3. In [Student Records](http://127.0.0.1:8000/students), compare **STU009** and **STU010**. Both score 2 out of 6. STU009 has one severe attendance concern (Moderate priority). STU010 falls short in both attendance and exams (High priority).
4. In [What-If Analysis](http://127.0.0.1:8000/simulator), load **STU010** and raise exam marks from 55% to 60%. Run the simulation. Only attendance still raises a concern, so the simulated priority drops to Moderate. The saved record stays High.

| Students | Low | Moderate | High |
|---:|---:|---:|---:|
| 10 | 3 | 4 | 3 |

The class averages are **74.4% attendance**, **63.5% exam marks** and **79.2% assignment completion**.

For your own synthetic records, use the [blank CSV template](data/student_template.csv). Each UTF-8 file can contain up to 1,000 data rows and must fit within 2 MiB. See the [import rules](docs/API_CONTRACT.md#csv-import) for field names and validation errors.

## 🧪 Testing and Documentation

Run the backend tests from the repository root with the virtual environment active.

```bash
python -m pytest -v
```

* [Classification rules](docs/CLASSIFICATION_RULES.md) — Default thresholds, worked examples and limitations
* [API contract](docs/API_CONTRACT.md) — Endpoints, request bodies, responses and errors
* [Interactive API](http://127.0.0.1:8000/docs) and [health check](http://127.0.0.1:8000/api/health) — Available while the server is running
* [Development and AI disclosure](AI_DISCLOSURE.md) — How the team used and reviewed AI assistance

## 👥 Contributors

Team StackStorm built AcadPulse at INNOVI 2026.

| Contributor | GitHub | Role |
|---|---|---|
| Anand Mohan Shenoy | [@anandshenoy29](https://github.com/anandshenoy29) | Backend and Analytics Lead |
| Prince Abraham Nadar | [@princenadar02](https://github.com/princenadar02) | Frontend and UI/UX Lead |

[See each contributor’s work](docs/CONTRIBUTIONS.md)

## 🎥 Project Demonstration

Click to watch the demo!

<div align="center">
  <a href="https://drive.google.com/file/d/1Q3oBIfNN1soJoybdMbObPXBiTCbuC8bV/view?usp=drive_link">
    <img src="assets/demo.png" alt="Click to Watch" width="100%">
  </a>
</div>
