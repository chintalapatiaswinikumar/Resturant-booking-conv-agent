from app.dialogue import process_message
from app.database import list_reservations, get_reservation
import uuid

def sid(): return str(uuid.uuid4())

def test_multiturn_standalone_five_is_retained():
    s=sid()
    a=process_message(s,"I want to book a table")
    assert "How many guests" in a["reply"]
    b=process_message(s,"five")
    assert b["missing"] == ["booking_date","booking_time","seating_preference","customer_name"]
    assert b["collected"]["party_size"] == 5

def test_full_booking_and_confirm_write():
    s=sid()
    a=process_message(s,"Book a table for 4 tomorrow at 8 pm indoor")
    assert a["missing"] == ["customer_name"]
    a=process_message(s,"Priya Shah")
    assert a["status"] == "awaiting_confirmation"
    b=process_message(s,"yes")
    assert b["status"] == "confirmed"
    assert b["reservation_id"].startswith("RB-")
    assert any(x["reservation_id"] == b["reservation_id"] for x in list_reservations())

def test_booking_name_is_required_and_saved():
    s=sid()
    result=process_message(s,"Book a table for 2 tomorrow at 6 pm indoor")
    assert result["missing"] == ["customer_name"]
    result=process_message(s,"Booking name is Alex Martin")
    assert result["status"] == "awaiting_confirmation"
    assert result["booking_details"]["customer_name"] == "Alex Martin"

def test_show_last_booking_details_in_same_session():
    s=sid()
    process_message(s,"Book a table for party size 2 tomorrow at 6 pm indoor; booking name is Sam Lee")
    booked=process_message(s,"yes")
    result=process_message(s,"What are my booking details?")
    assert result["status"] == "reservation_details"
    assert result["reservation"]["reservation_id"] == booked["reservation_id"]

def test_decline_does_not_write():
    s=sid()
    process_message(s,"Book a table for 2 tomorrow at 6 pm outdoor; booking name is Sam Lee")
    before=len(list_reservations())
    result=process_message(s,"no")
    assert result["status"] == "not_booked"
    assert len(list_reservations()) == before

def test_unavailable_slot_offers_alternatives():
    s=sid()
    result=process_message(s,"Book a table for 4 today at 7 pm window; booking name is Sam Lee")
    assert result["status"] == "unavailable"
    assert len(result["alternatives"]) > 0

def test_correction_updates_date_and_rechecks():
    s=sid()
    process_message(s,"Book a table for 3 tomorrow at 6 pm indoor; booking name is Sam Lee")
    result=process_message(s,"Make it Friday instead")
    assert result["status"] == "awaiting_confirmation"
    assert result["booking_details"]["party_size"] == 3
    assert result["booking_details"]["booking_time"] == "18:00"

def test_invalid_party_size_is_rejected():
    s=sid()
    result=process_message(s,"Book a table for 20 tomorrow at 6 pm indoor")
    assert result["status"] == "invalid"
    assert "between 1 and 12" in result["reply"]

def test_out_of_hours_time_is_rejected():
    s=sid()
    result=process_message(s,"Book a table for 2 tomorrow at 2 am indoor")
    assert result["status"] == "invalid"
    assert "10:00" in result["reply"]

def test_any_seating_variant_can_be_booked():
    s=sid()
    result=process_message(s,"Book a table for 2 tomorrow at 6 pm Any Seating; booking name is Sam Lee")
    assert result["status"] == "awaiting_confirmation"
    assert result["booking_details"]["seating_preference"] == "any"

def test_cancel_requires_valid_reservation_id_and_confirmation():
    s=sid()
    process_message(s,"Book a table for 2 tomorrow at 6 pm indoor; booking name is Sam Lee")
    booked=process_message(s,"yes")
    c=process_message(s,f"cancel reservation {booked['reservation_id']}")
    assert c["status"] == "awaiting_cancel_confirmation"
    done=process_message(s,"yes")
    assert done["status"] == "cancelled"

def test_cancel_accepts_reservation_id_in_the_next_message():
    s=sid()
    process_message(s,"Book a table for 2 tomorrow at 6 pm indoor; booking name is Sam Lee")
    booked=process_message(s,"yes")
    prompt=process_message(s,"cancel my booking")
    assert prompt["status"] == "awaiting_cancel_reservation_id"
    found=process_message(s, booked["reservation_id"])
    assert found["status"] == "awaiting_cancel_confirmation"
    assert found["reservation"]["reservation_id"] == booked["reservation_id"]

def test_modify_confirmed_booking_updates_all_fields_and_keeps_id():
    s=sid()
    process_message(s,"Book a table for 2 tomorrow at 6 pm indoor; booking name is Sam Lee")
    booked=process_message(s,"yes")
    rid=booked["reservation_id"]
    change=process_message(s,
        f"Change reservation {rid} to 5 guests tomorrow at 8 pm outdoor; change name to Priya Shah")
    assert change["status"] == "awaiting_confirmation"
    assert change["booking_details"] == {
        "party_size":5, "booking_date":change["booking_details"]["booking_date"],
        "booking_time":"20:00", "seating_preference":"outdoor", "customer_name":"Priya Shah"}
    done=process_message(s,"yes")
    assert done["status"] == "modified"
    assert done["reservation_id"] == rid
    saved=get_reservation(rid)
    assert saved["party_size"] == 5
    assert saved["booking_time"] == "20:00"
    assert saved["seating_preference"] == "outdoor"
    assert saved["customer_name"] == "Priya Shah"

def test_modify_last_booking_supports_natural_language_party_size():
    s=sid()
    process_message(s,"Book a table for 2 tomorrow at 6 pm indoor; booking name is Sam Lee")
    booked=process_message(s,"yes")
    proposed=process_message(s,"can you increase it from 2 to 5")
    assert proposed["status"] == "awaiting_confirmation"
    assert proposed["booking_details"]["party_size"] == 5
    done=process_message(s,"yes")
    assert done["status"] == "modified"
    assert done["reservation_id"] == booked["reservation_id"]
