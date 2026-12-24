# AcadPulse API Contract

AcadPulse API v1.0.0 runs at `http://127.0.0.1:8000` by default. Follow the [setup instructions](../README.md) to start the server, then open the [interactive documentation](http://127.0.0.1:8000/docs).

The browser uses relative paths. The API has no authentication. Keep it on localhost and use synthetic or anonymized records only.

## Try a Request Without Saving Data

Run this example in Bash or Zsh with the server running. In the interactive documentation, you can also paste the JSON body into `POST /api/analyze`.

```bash
curl -X POST http://127.0.0.1:8000/api/analyze \
  -H 'Content-Type: application/json' \
  -d '{"student_id":"STU010","attendance_percentage":70,"examination_marks":55,"assignment_completion":85}'
```

With the [default thresholds](CLASSIFICATION_RULES.md#default-thresholds), the response includes `support_score` of 2, `concern_count` of 2 and `support_priority` of `"High"`. Changing `examination_marks` to 60 leaves one concern and returns `"Moderate"`. Neither request creates or updates a student.

## Available Endpoints

| Method | Endpoint | Purpose | Success Status |
|---|---|---|---|
| GET | /api/health | Backend health check | 200 |
| GET | /api/students | Retrieve analyzed student records | 200 |
| POST | /api/students | Create a student record | 201 |
| GET | /api/students/{student_id} | Individual student analysis | 200 |
| PUT | /api/students/{student_id} | Update academic indicators | 200 |
| DELETE | /api/students/{student_id} | Delete a student | 204 |
| GET | /api/students/{student_id}/mentoring | Retrieve mentoring records | 200 |
| POST | /api/students/{student_id}/mentoring | Create mentoring record | 201 |
| GET | /api/students/{student_id}/mentoring/{mentoring_id} | Retrieve individual mentoring record | 200 |
| PUT | /api/students/{student_id}/mentoring/{mentoring_id} | Update mentoring record | 200 |
| DELETE | /api/students/{student_id}/mentoring/{mentoring_id} | Delete mentoring record | 204 |
| POST | /api/students/upload | Import CSV records | 201 |
| GET | /api/dashboard | Dashboard analytics | 200 |
| GET | /api/reports/csv | Download academic report | 200 |
| GET | /api/rules | Retrieve classification thresholds | 200 |
| PUT | /api/rules | Update classification thresholds | 200 |
| POST | /api/analyze | Non-persistent what-if analysis | 200 |

## CSV Resource Downloads

The following application routes provide downloadable
CSV resources:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/import/template` | Download the blank student CSV template |
| GET | `/import/sample` | Download the synthetic sample dataset |

These routes return CSV files and are not included in
the automatically generated API documentation.

## Student Creation and What-if Analysis

Content-Type: application/json

```json
{
  "student_id": "STU003",
  "attendance_percentage": 54,
  "examination_marks": 35,
  "assignment_completion": 40
}
```

All fields are mandatory. Academic indicators must be finite
JSON numbers between 0 and 100.

Student IDs are trimmed, converted to uppercase, and must
contain 1–30 ASCII letters, digits, hyphens or underscores.
For example, ` stu003 ` and `STU003` identify the same student.

## Standard Analyzed Student Response

Example using the default classification thresholds:

```json
{
  "student_id": "STU003",
  "attendance_percentage": 54,
  "examination_marks": 35,
  "assignment_completion": 40,
  "indicator_scores": {
    "attendance": 2,
    "examination": 2,
    "assignment": 2
  },
  "support_score": 6,
  "concern_count": 3,
  "support_priority": "High",
  "reasons": [
    "Attendance of 54% is below the severe-concern threshold of 60.0%.",
    "Examination marks of 35% is below the severe-concern threshold of 40.0%.",
    "Assignment completion of 40% is below the severe-concern threshold of 50.0%."
  ],
  "classification_reason": "3 academic indicators raise concerns, resulting in high support priority.",
  "recommendations": [
    "Prioritize a supportive meeting to understand attendance difficulties.",
    "Consider individualized mentoring or remedial instruction.",
    "Discuss assignment barriers and consider an achievable completion plan."
  ]
}
```

Reason and recommendation strings are generated dynamically.
The frontend must display them rather than calculate its own.

## Student List

GET /api/students returns an object containing:

- total: Number of students.
- students: Array of standard analyzed student responses.

## Student Update

PUT /api/students/{student_id}

```json
{
  "attendance_percentage": 95,
  "examination_marks": 88,
  "assignment_completion": 100
}
```

Student IDs cannot be modified.

## CSV Import

POST /api/students/upload

Content-Type: multipart/form-data

File field: file

Use the [blank template](../data/student_template.csv) or the [sample dataset](../data/sample_students.csv). Both use the following header.

```csv
student_id,attendance_percentage,examination_marks,assignment_completion
```

- Maximum file size: 2 MiB (HTTP 413 if exceeded).
- Maximum data rows: 1,000, excluding the header (HTTP 422 if exceeded).

Successful response:

```json
{
  "message": "Student records imported successfully.",
  "imported_count": 10
}
```

The import is atomic. Invalid rows or duplicate identifiers
prevent the entire file from being imported.

CSV validation error example:

```json
{
  "detail": {
    "message": "CSV validation failed.",
    "errors": [
      {
        "row": 3,
        "field": "attendance_percentage",
        "message": "Input should be less than or equal to 100"
      }
    ]
  }
}
```

The CSV file must use UTF-8 encoding. UTF-8 files containing
a byte order mark (BOM) are also supported.

The file must contain exactly the four required columns,
although their order may vary.

Malformed files and invalid headers return HTTP 400.
Invalid records return HTTP 422.
Duplicate identifiers return HTTP 409.
If both validation errors and duplicate identifiers are
present, HTTP 422 takes precedence.

A file containing only the header returns HTTP 422.

## Dashboard Response

GET /api/dashboard

Expected output for the ten-record sample dataset
using the default classification rules:

```json
{
  "total_students": 10,
  "priority_counts": {
    "Low": 3,
    "Moderate": 4,
    "High": 3
  },
  "averages": {
    "attendance_percentage": 74.399,
    "examination_marks": 63.5,
    "assignment_completion": 79.2
  },
  "indicator_concerns": {
    "attendance": 5,
    "examination": 4,
    "assignment": 3
  }
}
```

Average academic indicator values are rounded to a maximum
of three decimal places by the backend.

The frontend may apply additional display formatting
without modifying the underlying values.

Empty datasets return zero counts and null averages.

## Configurable Classification Rules

GET /api/rules and PUT /api/rules use the following
structure:

```json
{
  "attendance": {
    "preferred_threshold": 75,
    "severe_threshold": 60
  },
  "examination": {
    "preferred_threshold": 60,
    "severe_threshold": 40
  },
  "assignment": {
    "preferred_threshold": 80,
    "severe_threshold": 50
  }
}
```

PUT requires all three indicator configurations.

Thresholds must be between 0 and 100, and each severe
threshold must be lower than its preferred threshold.

Updated rules affect subsequent student analyses,
dashboard statistics, reports and what-if analysis.

## Report Download

GET /api/reports/csv

Content-Type: text/csv

Filename: acadpulse_student_report.csv

The report contains 13 columns, including academic
indicators, individual scores, overall priority,
classification reasons and recommendations.

The CSV report contains the following columns, in order:

1. `student_id`
2. `attendance_percentage`
3. `examination_marks`
4. `assignment_completion`
5. `attendance_score`
6. `examination_score`
7. `assignment_score`
8. `support_score`
9. `concern_count`
10. `support_priority`
11. `reasons`
12. `classification_reason`
13. `recommendations`

Multiple reasons and recommendations are joined using
a pipe (`|`) separator.

When no student records exist, the report contains only
the CSV headers.

## What-if Analysis

POST /api/analyze accepts the standard student creation
request and returns the standard analyzed student response.

This endpoint does not create or modify student records.

## Mentoring Records Management

Faculty can create and maintain mentoring records associated
with existing student identifiers.

### Create and Update Request

Content-Type: application/json

```json
{
  "support_action": "Arrange remedial instruction.",
  "notes": "Prepare a revision plan.",
  "status": "Planned"
}
```

### Validation Rules

- support_action: Required, 1–500 characters.
- notes: Maximum 2000 characters.
- status: Planned, In Progress or Completed.
- During creation, notes default to an empty string and
  status defaults to Planned.
- During updates, all three fields are required.

### Individual Mentoring Record Response

```json
{
  "mentoring_id": 1,
  "student_id": "STU001",
  "support_action": "Arrange remedial instruction.",
  "notes": "Prepare a revision plan.",
  "status": "Planned",
  "created_at": "2026-12-20 17:30:00",
  "updated_at": "2026-12-20 17:30:00"
}
```

Timestamps are generated automatically in UTC and returned
in the `YYYY-MM-DD HH:MM:SS` format.

The frontend converts these timestamps to Indian Standard
Time (IST) for display.

### Mentoring List Response

The list endpoint returns:

- total: Number of mentoring records for the student.
- records: Array of mentoring records, newest ID first.

An empty list returns:

```json
{
  "total": 0,
  "records": []
}
```

### Behaviour

- One student can have multiple mentoring records.
- Records are persisted in SQLite.
- Mentoring records do not modify academic indicators
  or classification results.
- Recommendations do not automatically create mentoring records.
- Deleting a student also deletes their associated mentoring records.
- A mentoring record cannot be accessed through another student ID.
- Mentoring notes must contain synthetic or anonymized information only.
- Mentoring records are not included in the existing academic CSV report.

## Error Handling

| Status | Meaning |
|---|---|
| 400 | Malformed CSV or invalid headers |
| 404 | Student or mentoring record not found |
| 409 | Duplicate student identifier or database conflict |
| 413 | File size exceeds permitted limit |
| 422 | Invalid request data or CSV validation failure |
| 500 | Unexpected server error |

Handled API errors are returned under the `detail` property,
which may contain a string, a validation error array or a
structured CSV error object.

Unexpected server errors may return a generic HTTP 500
response. The frontend provides a fallback error message
when a structured error response is unavailable.

## Integration Guidelines

- Treat the backend as the source of truth.
- Do not duplicate classification logic in JavaScript.
- Refresh affected views after data or rule changes.
- Display textual support-priority labels with colors.
- Handle loading, empty, success and error states.
- Use synthetic or anonymized student records only.
