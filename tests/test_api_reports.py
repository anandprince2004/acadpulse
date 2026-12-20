from tests.api_helpers import SAMPLE_STUDENT

def test_empty_csv_report(client):
    from services.report_generator import REPORT_COLUMNS

    response = client.get("/api/reports/csv")

    assert response.status_code == 200
    assert response.text.strip().split(",") == REPORT_COLUMNS

def test_csv_report_export(client):
    import csv
    import io

    client.post("/api/students", json=SAMPLE_STUDENT)

    response = client.get("/api/reports/csv")

    assert response.status_code == 200
    assert "text/csv" in response.headers["content-type"]
    assert "acadpulse_student_report.csv" in (
        response.headers["content-disposition"]
    )

    records = list(csv.DictReader(io.StringIO(response.text)))

    assert len(records) == 1
    assert records[0]["student_id"] == "STU001"
    assert records[0]["support_score"] == "2"
    assert records[0]["support_priority"] == "High"
    assert records[0]["recommendations"]
    assert records[0]["classification_reason"]

def test_csv_report_after_update(client):
    import csv
    import io

    client.post("/api/students", json=SAMPLE_STUDENT)

    client.put("/api/students/STU001", json={
        "attendance_percentage": 95,
        "examination_marks": 85,
        "assignment_completion": 90
    })

    response = client.get("/api/reports/csv")

    assert response.status_code == 200

    records = list(csv.DictReader(io.StringIO(response.text)))

    assert records[0]["support_priority"] == "Low"
    assert records[0]["support_score"] == "0"
