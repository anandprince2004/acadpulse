import pytest
from tests.api_helpers import CSV_HEADER, SAMPLE_STUDENT, upload_csv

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
