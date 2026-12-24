# AcadPulse Contributors

## Anand Mohan Shenoy

[@anandshenoy29](https://github.com/anandshenoy29)

**Backend and Analytics Lead**

* Designed the SQLite schema and implemented data access for students, classification settings and mentoring records.
* Built the [FastAPI application](../main.py), [validation schemas](../schemas.py) and [REST endpoints](API_CONTRACT.md).
* Implemented [classification](../services/classifier.py), [support recommendations](../services/recommendations.py), dashboard analytics and what-if analysis.
* Developed CSV validation, bulk imports and report generation.
* Wrote [automated backend tests](../tests/) and documented the API and scoring rules.

## Prince Abraham Nadar

[@princenadar02](https://github.com/princenadar02)

**Frontend and UI/UX Lead**

* Designed the visual identity, responsive layout and navigation using [Jinja2 templates](../templates/), CSS and Bootstrap.
* Built the dashboard and Chart.js visualizations, student search and filtering, record forms and individual analysis views.
* Connected the interface to the API through [shared JavaScript utilities](../static/js/common.js) and handled loading, empty, success and error states.
* Implemented the import, report, mentoring, settings and simulation interfaces.
* Integrated local frontend assets, refined accessibility, documented the interface and tested responsive and offline behaviour.

## Shared Work

Both developers selected the architecture, integrated the frontend and backend, and verified the workflow from data entry through analysis and reporting. They also prepared the documentation, screenshots, presentation and recorded demonstration.

See the [project overview](../README.md) and [AI assistance disclosure](../AI_DISCLOSURE.md).
