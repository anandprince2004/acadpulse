import pytest
from tests.api_helpers import SAMPLE_STUDENT

MENTORING_URL = "/api/students/STU001/mentoring"

SAMPLE_MENTORING = {
    "support_action": "Arrange remedial instruction.",
    "notes": "Prepare a revision plan.",
    "status": "Planned"
}

def test_mentoring_api_crud(client):
    client.post("/api/students", json=SAMPLE_STUDENT)

    response = client.post(
        MENTORING_URL,
        json=SAMPLE_MENTORING
    )

    assert response.status_code == 201

    mentoring_id = response.json()["mentoring_id"]
    record_url = f"{MENTORING_URL}/{mentoring_id}"

    response = client.get(MENTORING_URL)

    assert response.status_code == 200
    assert response.json()["total"] == 1

    response = client.get(record_url)

    assert response.status_code == 200
    assert response.json()["status"] == "Planned"

    response = client.put(record_url, json={
        **SAMPLE_MENTORING,
        "status": "Completed"
    })

    assert response.status_code == 200
    assert response.json()["status"] == "Completed"

    response = client.delete(record_url)

    assert response.status_code == 204
    assert client.get(MENTORING_URL).json()["total"] == 0

@pytest.mark.parametrize("payload", [
    {
        "support_action": "   "
    },
    {
        "support_action": "Arrange mentoring.",
        "status": "Unknown"
    },
    {
        "notes": "Missing support action."
    }
])

def test_invalid_mentoring_input(client, payload):
    client.post("/api/students", json=SAMPLE_STUDENT)

    response = client.post(MENTORING_URL, json=payload)

    assert response.status_code == 422
    assert client.get(MENTORING_URL).json()["total"] == 0

def test_mentoring_student_not_found(client):
    response = client.post(
        "/api/students/STU999/mentoring",
        json=SAMPLE_MENTORING
    )

    assert response.status_code == 404

def test_cross_student_mentoring_access(client):
    client.post("/api/students", json=SAMPLE_STUDENT)

    client.post("/api/students", json={
        **SAMPLE_STUDENT,
        "student_id": "STU002"
    })

    response = client.post(
        MENTORING_URL,
        json=SAMPLE_MENTORING
    )

    mentoring_id = response.json()["mentoring_id"]

    incorrect_url = (
        f"/api/students/STU002/mentoring/{mentoring_id}"
    )

    assert client.get(incorrect_url).status_code == 404

    assert client.put(
        incorrect_url,
        json=SAMPLE_MENTORING
    ).status_code == 404

    assert client.delete(incorrect_url).status_code == 404

    assert client.get(MENTORING_URL).json()["total"] == 1

def test_mentoring_after_student_deletion(client):
    client.post("/api/students", json=SAMPLE_STUDENT)

    client.post(MENTORING_URL, json=SAMPLE_MENTORING)

    response = client.delete("/api/students/STU001")

    assert response.status_code == 204
    assert client.get(MENTORING_URL).status_code == 404

def test_invalid_mentoring_id(client):
    client.post("/api/students", json=SAMPLE_STUDENT)

    response = client.get(f"{MENTORING_URL}/0")

    assert response.status_code == 422
