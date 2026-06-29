import pytest
from fastapi.testclient import TestClient

import database
from main import app


@pytest.fixture
def client(tmp_path):
    # each test gets its own isolated SQLite file so tests can't interfere
    database.DB_PATH = str(tmp_path / "test_notes.db")
    with TestClient(app) as c:
        yield c
