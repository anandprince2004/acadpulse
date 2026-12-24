# AI Assistance in AcadPulse

## How the application works

AcadPulse uses [configurable Python rules](services/classifier.py) to calculate support priorities and explain each result. It requires no language model, external AI service or paid subscription. The [what-if simulator](routes/analysis.py) applies the same rules to hypothetical inputs without saving them.

## How the team used ChatGPT

Anand Mohan Shenoy and Prince Abraham Nadar used OpenAI’s ChatGPT for project planning and separate backend and frontend development tasks.

| Area | Assistance |
|---|---|
| Design | Comparing technologies, planning the database schema, defining API contracts and discussing scoring rules |
| Backend | Generating and debugging Python code for validation, data access, APIs and analysis |
| Frontend | Generating Jinja2 templates, HTML, CSS and JavaScript, integrating Bootstrap and Chart.js, and reviewing accessibility and responsive layouts |
| Testing | Creating synthetic student records, drafting automated tests and planning manual integration checks |
| Documentation | Drafting and revising the README, technical guides, presentation slides, speaker notes, rehearsal scripts and practice questions |
| Presentation assets | Removing the background from the INNOVI logo |

## Review and responsibility

The [developers](docs/CONTRIBUTIONS.md) reviewed and integrated generated code, ran automated backend tests and checked the interface and end-to-end workflows manually. They remain responsible for implementation decisions and documentation.

These checks covered software behaviour. The [default thresholds](docs/CLASSIFICATION_RULES.md#default-thresholds) still require academic review before use in an institutional setting.
