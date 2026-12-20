import pytest
from tests.api_helpers import DEFAULT_RULES, SAMPLE_STUDENT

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
