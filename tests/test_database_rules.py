import sqlite3
import pytest

from database import (
    initialize_database,
    get_classification_rules,
    update_classification_rules
)

def test_default_classification_rules(db_path):
    rules = get_classification_rules(db_path)

    assert rules == {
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

def test_rule_update_persistence(db_path):
    rules = {
        "attendance": {
            "preferred_threshold": 80,
            "severe_threshold": 65
        }
    }

    update_classification_rules(rules, db_path)
    initialize_database(db_path)

    updated = get_classification_rules(db_path)
    assert updated["attendance"] == rules["attendance"]

def test_invalid_rule_update_rollback(db_path):
    original_rules = get_classification_rules(db_path)

    invalid_rules = {
        "attendance": {
            "preferred_threshold": 85,
            "severe_threshold": 65
        },
        "examination": {
            "preferred_threshold": 40,
            "severe_threshold": 60
        }
    }

    with pytest.raises(sqlite3.IntegrityError):
        update_classification_rules(invalid_rules, db_path)

    assert get_classification_rules(db_path) == original_rules
