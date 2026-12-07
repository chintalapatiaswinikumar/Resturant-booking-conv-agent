from app.service import process_message, SESSIONS, DB_PATH
import uuid

def test_missing_fields_prompt():
    sid = "test-" + str(uuid.uuid4())
    result = process_message(sid, "I want to book a table for 3")
    assert "date" in result["reply"].lower() or "time" in result["reply"].lower()

def test_confirmation_writes_reservation():
    sid = "test-" + str(uuid.uuid4())
    process_message(sid, "Book a table for 2 tomorrow at 8 pm indoor")
    result = process_message(sid, "yes")
    assert result["status"] == "confirmed"
    assert result["reply"].find("RB-") >= 0
