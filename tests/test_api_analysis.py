from tests.api_helpers import DEFAULT_RULES, SAMPLE_STUDENT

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
