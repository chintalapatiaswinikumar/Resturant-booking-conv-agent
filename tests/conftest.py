import pytest
from app import database
from app.dialogue import reset_sessions

@pytest.fixture(autouse=True)
def clean_state(tmp_path, monkeypatch):
    # Tests must never reset the SQLite database used by a running local API.
    # All database helpers resolve this module variable at call time, so this
    # redirects every test to an isolated temporary file.
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "restaurant-test.db")
    reset_sessions()
    database.initialize_database(reset_demo=True)
    yield
