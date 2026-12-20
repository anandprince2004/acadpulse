from fastapi.testclient import TestClient
from main import create_app
from tests.api_helpers import SAMPLE_STUDENT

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
