import pytest
from fastapi.testclient import TestClient
from main import create_app

SAMPLE_STUDENT = {
    "student_id": "STU001",
    "attendance_percentage": 70,
    "examination_marks": 55,
    "assignment_completion": 85
}

@pytest.fixture
def client(tmp_path):
    test_app = create_app(db_path=tmp_path / "test.db")

    with TestClient(test_app) as test_client:
        yield test_client

def test_health_check(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "application": "AcadPulse",
        "version": "1.0.0"
    }

def test_create_and_list_students(client):
    response = client.post(
        "/api/students", json=SAMPLE_STUDENT
    )

    assert response.status_code == 201
    assert response.json()["support_priority"] == "High"
    assert response.json()["support_score"] == 2

    response = client.get("/api/students")

    assert response.status_code == 200
    assert response.json()["total"] == 1

def test_get_individual_student(client):
    client.post("/api/students", json=SAMPLE_STUDENT)

    response = client.get("/api/students/stu001")

    assert response.status_code == 200
    assert response.json()["student_id"] == "STU001"
    assert len(response.json()["reasons"]) == 3

def test_update_and_delete_student(client):
    client.post("/api/students", json=SAMPLE_STUDENT)

    updated_data = {
        "attendance_percentage": 95,
        "examination_marks": 85,
        "assignment_completion": 90
    }

    response = client.put(
        "/api/students/STU001", json=updated_data
    )

    assert response.status_code == 200
    assert response.json()["support_priority"] == "Low"

    response = client.delete("/api/students/STU001")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get("/api/students").json()["total"] == 0

def test_duplicate_student(client):
    client.post("/api/students", json=SAMPLE_STUDENT)

    duplicate = {
        **SAMPLE_STUDENT,
        "student_id": "stu001"
    }

    response = client.post(
        "/api/students", json=duplicate
    )

    assert response.status_code == 409

def test_invalid_student(client):
    invalid_data = {
        **SAMPLE_STUDENT,
        "attendance_percentage": 110
    }

    response = client.post(
        "/api/students", json=invalid_data
    )

    assert response.status_code == 422
    assert client.get("/api/students").json()["total"] == 0

def test_student_not_found(client):
    response = client.get("/api/students/STU999")

    assert response.status_code == 404

CSV_HEADER = (
    "student_id,attendance_percentage,"
    "examination_marks,assignment_completion\n"
)

def upload_csv(client, content):
    if isinstance(content, str):
        content = content.encode("utf-8")

    return client.post(
        "/api/students/upload",
        files={
            "file": (
                "students.csv",
                content,
                "text/csv"
            )
        }
    )

def test_valid_csv_import(client):
    content = CSV_HEADER + (
        "STU001,92,85,95\n"
        "STU002,54,35,40\n"
    )

    response = upload_csv(client, content)

    assert response.status_code == 201
    assert response.json()["imported_count"] == 2
    assert client.get("/api/students").json()["total"] == 2

@pytest.mark.parametrize("content, expected_status", [
    (
        CSV_HEADER + "STU001,92,85,95\nSTU002,110,35,40\n",
        422
    ),
    (
        "student_id,attendance_percentage\nSTU001,90\n",
        400
    ),
    (
        CSV_HEADER + "STU001,92,85,95\nstu001,54,35,40\n",
        409
    ),
    (
        CSV_HEADER,
        422
    ),
    (
        CSV_HEADER + 'STU001,"90,85,95\n',
        400
    ),
    (
        CSV_HEADER + "STU001,90,85\n",
        422
    )
])

def test_invalid_csv_import(client, content, expected_status):
    response = upload_csv(client, content)

    assert response.status_code == expected_status
    assert client.get("/api/students").json()["total"] == 0

def test_csv_existing_student_conflict(client):
    client.post("/api/students", json=SAMPLE_STUDENT)

    content = CSV_HEADER + (
        "STU002,92,85,95\n"
        "STU001,90,85,90\n"
    )

    response = upload_csv(client, content)

    assert response.status_code == 409
    assert client.get("/api/students").json()["total"] == 1

def test_csv_record_limit(client):
    content = CSV_HEADER + "".join(
        f"STU{i:04d},90,85,95\n"
        for i in range(1001)
    )

    response = upload_csv(client, content)

    assert response.status_code == 422
    assert client.get("/api/students").json()["total"] == 0

def test_csv_file_size_limit(client):
    content = b"x" * (2 * 1024 * 1024 + 1)

    response = upload_csv(client, content)

    assert response.status_code == 413

def test_empty_dashboard(client):
    response = client.get("/api/dashboard")

    assert response.status_code == 200

    assert response.json() == {
        "total_students": 0,
        "priority_counts": {
            "Low": 0,
            "Moderate": 0,
            "High": 0
        },
        "averages": {
            "attendance_percentage": None,
            "examination_marks": None,
            "assignment_completion": None
        },
        "indicator_concerns": {
            "attendance": 0,
            "examination": 0,
            "assignment": 0
        }
    }

def test_sample_dataset_dashboard(client):
    from pathlib import Path

    sample_path = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "sample_students.csv"
    )

    response = upload_csv(client, sample_path.read_bytes())

    assert response.status_code == 201
    assert response.json()["imported_count"] == 10

    response = client.get("/api/dashboard")

    assert response.status_code == 200

    assert response.json() == {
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

def test_dashboard_after_student_update(client):
    client.post("/api/students", json=SAMPLE_STUDENT)

    response = client.get("/api/dashboard")

    assert response.json()["priority_counts"]["High"] == 1

    client.put("/api/students/STU001", json={
        "attendance_percentage": 95,
        "examination_marks": 85,
        "assignment_completion": 90
    })

    response = client.get("/api/dashboard")

    assert response.json()["priority_counts"]["High"] == 0
    assert response.json()["priority_counts"]["Low"] == 1

    client.delete("/api/students/STU001")

    response = client.get("/api/dashboard")

    assert response.json()["total_students"] == 0

def test_student_data_persistence(tmp_path):
    db_path = tmp_path / "persistent.db"

    with TestClient(create_app(db_path)) as first_client:
        response = first_client.post(
            "/api/students",
            json=SAMPLE_STUDENT
        )

        assert response.status_code == 201

    with TestClient(create_app(db_path)) as second_client:
        response = second_client.get("/api/students/STU001")

        assert response.status_code == 200
        assert response.json()["student_id"] == "STU001"
        assert response.json()["support_priority"] == "High"

def test_large_dataset_dashboard(client):
    content = CSV_HEADER + "".join(
        f"STU{i:04d},90,85,95\n"
        for i in range(1, 1001)
    )

    response = upload_csv(client, content)

    assert response.status_code == 201
    assert response.json()["imported_count"] == 1000

    response = client.get("/api/dashboard")

    assert response.status_code == 200
    assert response.json()["total_students"] == 1000

    assert response.json()["priority_counts"] == {
        "Low": 1000,
        "Moderate": 0,
        "High": 0
    }

    response = client.get("/api/students")

    assert response.status_code == 200
    assert response.json()["total"] == 1000
    assert len(response.json()["students"]) == 1000

def test_student_api_response_contract(client):
    response = client.post(
        "/api/students",
        json=SAMPLE_STUDENT
    )

    assert response.status_code == 201

    assert set(response.json().keys()) == {
        "student_id",
        "attendance_percentage",
        "examination_marks",
        "assignment_completion",
        "indicator_scores",
        "support_score",
        "concern_count",
        "support_priority",
        "reasons",
        "classification_reason",
        "recommendations"
    }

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

DEFAULT_RULES = {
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

def test_get_classification_rules(client):
    response = client.get("/api/rules")
    assert response.status_code == 200
    assert response.json() == DEFAULT_RULES

def test_updated_rules_integration(client):
    import csv
    import io

    client.post("/api/students", json=SAMPLE_STUDENT)

    updated_rules = {
        "attendance": {
            "preferred_threshold": 70,
            "severe_threshold": 60
        },
        "examination": {
            "preferred_threshold": 55,
            "severe_threshold": 40
        },
        "assignment": {
            "preferred_threshold": 80,
            "severe_threshold": 50
        }
    }

    response = client.put("/api/rules", json=updated_rules)
    assert response.status_code == 200
    assert response.json() == updated_rules

    response = client.get("/api/students/STU001")
    assert response.json()["support_priority"] == "Low"

    response = client.get("/api/students")
    assert response.json()["students"][0]["support_priority"] == "Low"

    response = client.get("/api/dashboard")
    assert response.json()["priority_counts"]["Low"] == 1
    assert response.json()["priority_counts"]["High"] == 0

    response = client.get("/api/reports/csv")
    records = list(csv.DictReader(io.StringIO(response.text)))
    assert records[0]["support_priority"] == "Low"
    assert records[0]["support_score"] == "0"

@pytest.mark.parametrize("preferred, severe", [
    (50, 60),
    (60, 60),
    (110, 60)
])

def test_invalid_classification_rules(client, preferred, severe):
    invalid_rules = {
        **DEFAULT_RULES,
        "attendance": {
            "preferred_threshold": preferred,
            "severe_threshold": severe
        }
    }

    response = client.put("/api/rules", json=invalid_rules)
    assert response.status_code == 422

    response = client.get("/api/rules")
    assert response.json() == DEFAULT_RULES

def test_what_if_analysis(client):
    client.post("/api/students", json=SAMPLE_STUDENT)

    simulated_data = {
        "student_id": "STU001",
        "attendance_percentage": 95,
        "examination_marks": 85,
        "assignment_completion": 90
    }

    response = client.post(
        "/api/analyze",
        json=simulated_data
    )

    assert response.status_code == 200
    assert response.json()["support_priority"] == "Low"
    assert response.json()["support_score"] == 0

    response = client.get("/api/students/STU001")

    assert response.json()["attendance_percentage"] == 70
    assert response.json()["support_priority"] == "High"

def test_what_if_without_existing_student(client):
    response = client.post(
        "/api/analyze",
        json=SAMPLE_STUDENT
    )

    assert response.status_code == 200
    assert response.json()["support_priority"] == "High"

    response = client.get("/api/students")

    assert response.json()["total"] == 0

def test_invalid_what_if_input(client):
    invalid_data = {
        **SAMPLE_STUDENT,
        "examination_marks": 120
    }

    response = client.post(
        "/api/analyze",
        json=invalid_data
    )

    assert response.status_code == 422

def test_what_if_with_configurable_rules(client):
    updated_rules = {
        **DEFAULT_RULES,
        "attendance": {
            "preferred_threshold": 70,
            "severe_threshold": 60
        },
        "examination": {
            "preferred_threshold": 55,
            "severe_threshold": 40
        }
    }

    response = client.put("/api/rules", json=updated_rules)

    assert response.status_code == 200

    response = client.post(
        "/api/analyze",
        json=SAMPLE_STUDENT
    )

    assert response.status_code == 200
    assert response.json()["support_priority"] == "Low"
    assert response.json()["support_score"] == 0
