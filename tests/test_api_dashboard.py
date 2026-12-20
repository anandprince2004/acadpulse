from tests.api_helpers import CSV_HEADER, SAMPLE_STUDENT, upload_csv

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
