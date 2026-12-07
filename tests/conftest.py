import pytest
from app.database import initialize_database
from app.dialogue import reset_sessions

@pytest.fixture(autouse=True)
def clean_state():
    reset_sessions()
    initialize_database(reset_demo=True)
    yield
