from app.nlp import detect_intent, extract_entities

def test_intent_booking():
    assert detect_intent("I want to reserve a table") == "book"

def test_extract_booking_fields():
    result = extract_entities("Book a table for 4 tomorrow at 7 pm by the window")
    assert result["party_size"] == 4
    assert result["booking_time"] == "19:00"
    assert result["seating_preference"] == "window"
    assert "booking_date" in result
