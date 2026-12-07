from app.nlp import detect_intent, extract_entities

def test_intent_book():
    assert detect_intent("I want to reserve a table") == "book"

def test_intent_cancel():
    assert detect_intent("please cancel my reservation") == "cancel"

def test_extract_all_entities():
    d = extract_entities("Book a table for five tomorrow at 7 pm by the window")
    assert d["party_size"] == 5
    assert d["booking_time"] == "19:00"
    assert d["seating_preference"] == "window"
    assert "booking_date" in d

def test_standalone_party_size():
    assert extract_entities("five")["party_size"] == 5
    assert extract_entities("5")["party_size"] == 5
    assert extract_entities("five people")["party_size"] == 5

def test_party_size_label_variants():
    assert extract_entities("party size 5")["party_size"] == 5
    assert extract_entities("part size five")["party_size"] == 5
    assert extract_entities("size 5")["party_size"] == 5

def test_extract_booking_name():
    assert extract_entities("Booking name is Priya Shah")["customer_name"] == "Priya Shah"

def test_weekday_correction_entity():
    d = extract_entities("Make it Friday instead")
    assert "booking_date" in d

def test_seating_variants_are_canonical():
    cases = {
        "IN DOOR": "indoor",
        "Out door": "outdoor",
        "any seating": "any",
        "anyseating": "any",
        "any": "any",
    }
    for message, expected in cases.items():
        assert extract_entities(message)["seating_preference"] == expected
