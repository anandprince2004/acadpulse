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
