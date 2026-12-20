import pytest
from fastapi.testclient import TestClient
from main import create_app
from database import initialize_database

@pytest.fixture
def client(tmp_path):
    test_app = create_app(db_path=tmp_path / "test.db")

    with TestClient(test_app) as test_client:
        yield test_client

@pytest.fixture
def db_path(tmp_path):
    path = tmp_path / "test.db"
    initialize_database(path)
    return path
