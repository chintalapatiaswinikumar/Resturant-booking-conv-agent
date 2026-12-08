"""Multi-turn dialogue manager with explicit pending confirmation and corrections."""
import re
from copy import deepcopy
from app.nlp import detect_intent, extract_entities
from app.booking import REQUIRED, validate_details, lookup, find_alternatives, confirm, modify
from app.database import get_reservation, cancel_reservation

SESSIONS = {}

FIELD_QUESTIONS = {
    "party_size":"How many guests will be dining? You can reply with a number, for example 5.",
    "booking_date":"What date would you like? Say today, tomorrow, a weekday, or YYYY-MM-DD.",
    "booking_time":"What time would you prefer? For example, 7 pm.",
    "seating_preference":"Would you prefer indoor, outdoor, window, or any seating?",
    "customer_name":"What name should I use for the booking?"
}

def reset_sessions():
    SESSIONS.clear()

def _new_state():
    return {"intent":"book","details":{},"status":"collecting","candidate_tables":[],"alternatives":[]}

def _missing(details):
    return [field for field in REQUIRED if field not in details]

def _summary(d, table=None):
    table_text = f", table {table['table_id']}" if table else ""
    return (f"Booking name: {d['customer_name']}; {d['party_size']} guests on "
            f"{d['booking_date']} at {d['booking_time']}, "
            f"{d['seating_preference']} seating{table_text}")

def _is_booking_details_request(text):
    """Recognise a request to view an already-confirmed reservation."""
    return bool(re.search(
        r"\bmy\s+(?:booking|reservation)\b"
        r"|\b(?:booking|reservation)\s+(?:detail|details|info|information)\b"
        r"|\b(?:show|view|get|what(?:'s|\s+is))\b.*\b(?:booking|reservation)\b",
        text.casefold(),
    )) and "cancel" not in text.casefold()

def _reservation_details(record):
    name = record.get("customer_name") or "Guest"
    return (f"Reservation {record['reservation_id']} for {name}: {record['party_size']} guests on "
            f"{record['booking_date']} at {record['booking_time']}, "
            f"{record['seating_preference']} seating, table {record['table_id']}. "
            f"Status: {record['status']}.")

def _is_booking_name(value):
    return (bool(re.fullmatch(r"[A-Za-z][A-Za-z .'-]{0,79}", value.strip()))
            and value.casefold().strip() not in {"yes", "y", "no", "n", "cancel", "confirm"})

def _is_modify_request(text):
    """Use clear edit language as well as the statistical intent classifier."""
    return bool(re.search(r"\b(?:change|update|modify|move|reschedule|increase|decrease|rename|set)\b", text, re.I))

def _load_reservation_for_modification(state, reservation_id):
    record = get_reservation(reservation_id)
    if not record:
        return None
    if record["status"] != "CONFIRMED":
        return False
    state["intent"] = "modify"
    state["modifying_reservation_id"] = reservation_id
    state["details"] = {field: record[field] for field in REQUIRED}
    return record

def process_message(session_id: str, message: str):
    text = message.strip()
    low = text.lower()
    state = SESSIONS.setdefault(session_id, _new_state())

    if not text:
        return {"reply":"Please enter a message so I can help with your booking.","status":"needs_input"}

    # Handle yes/no only when the assistant is actually awaiting confirmation.
    if state["status"] == "awaiting_confirmation":
        if low in {"yes","y","confirm","confirm booking","please confirm"}:
            table = state["candidate_tables"][0]
            final = deepcopy(state["details"])
            modifying_id = state.get("modifying_reservation_id")
            if modifying_id:
                if not modify(modifying_id, final, table):
                    return {"reply":"That reservation is no longer available to update.", "status":"not_found"}
                state.update(_new_state())
                state["status"] = "completed"
                state["last_reservation_id"] = modifying_id
                return {"reply":f"Reservation {modifying_id} updated. Summary: {_summary(final, table)}.",
                        "status":"modified", "reservation_id":modifying_id,
                        "booking_summary":final, "table":table}
            rid = confirm(final,table)
            state.update(_new_state())
            state["status"] = "completed"
            state["last_reservation_id"] = rid
            return {"reply":f"Reservation confirmed. ID: {rid}. Summary: {_summary(final,table)}.",
                    "status":"confirmed","reservation_id":rid,"booking_summary":final,"table":table}
        if low in {"no","n","no thanks","don't confirm","do not confirm"}:
            state.update(_new_state())
            return {"reply":"No reservation was created. Your pending booking was discarded.","status":"not_booked"}
        # Any non yes/no response is treated as a possible correction. Keep the
        # previous slots, merge newly extracted values, and re-run validation/lookup.

    # Retrieve / cancel by synthetic reservation ID.
    rid_match = re.search(r"\bRB-[A-F0-9]{8}\b", text.upper())
    if _is_booking_details_request(text):
        # An ID works in any session. Without one, return this chat's last
        # confirmed reservation so users can simply ask "my booking details".
        rid = rid_match.group(0) if rid_match else state.get("last_reservation_id")
        if not rid:
            return {"reply":"Please provide your reservation ID (for example RB-1234ABCD) so I can show the booking details.",
                    "status":"needs_reservation_id"}
        record = get_reservation(rid)
        if not record:
            return {"reply":f"I couldn't find reservation {rid}. Please check the ID.",
                    "status":"not_found"}
        return {"reply":_reservation_details(record), "status":"reservation_details",
                "reservation":record}

    # A cancellation request can arrive in two messages: first the request,
    # then the reservation ID. Keep that context so the ID is not mistaken for
    # the start of a new booking.
    if state["status"] == "awaiting_cancel_reservation_id":
        if not rid_match:
            return {"reply":"Please provide the reservation ID (for example RB-1234ABCD) so I can find the booking.",
                    "status":"needs_reservation_id"}
        rid = rid_match.group(0)
        record = get_reservation(rid)
        if not record:
            return {"reply":f"I couldn't find reservation {rid}. Please check the ID.",
                    "status":"not_found"}
        state["pending_cancel_id"] = rid
        state["status"] = "awaiting_cancel_confirmation"
        return {"reply":f"I found {rid} for {record['party_size']} guests on {record['booking_date']} at {record['booking_time']}. Reply yes to cancel or no to keep it.",
                "status":"awaiting_cancel_confirmation","reservation":record}

    if detect_intent(text) == "cancel":
        if not rid_match:
            state["status"] = "awaiting_cancel_reservation_id"
            return {"reply":"Please provide the reservation ID (for example RB-1234ABCD) so I can find the booking.",
                    "status":"awaiting_cancel_reservation_id"}
        rid = rid_match.group(0)
        record = get_reservation(rid)
        if not record:
            return {"reply":f"I couldn't find reservation {rid}. Please check the ID.",
                    "status":"not_found"}
        state["pending_cancel_id"] = rid
        state["status"] = "awaiting_cancel_confirmation"
        return {"reply":f"I found {rid} for {record['party_size']} guests on {record['booking_date']} at {record['booking_time']}. Reply yes to cancel or no to keep it.",
                "status":"awaiting_cancel_confirmation","reservation":record}

    if state["status"] == "awaiting_cancel_confirmation":
        if low in {"yes","y","confirm"}:
            rid = state["pending_cancel_id"]
            ok = cancel_reservation(rid)
            state.update(_new_state())
            return {"reply":f"Reservation {rid} was cancelled." if ok else "The reservation could not be cancelled.",
                    "status":"cancelled" if ok else "service_error"}
        if low in {"no","n"}:
            state.update(_new_state())
            return {"reply":"Cancellation stopped. Your reservation remains active.","status":"cancel_stopped"}
    intent = detect_intent(text)
    entities = extract_entities(text)

    # A confirmed booking can be modified by ID in any session, or by referring
    # to "my booking" in the same chat. Load its current details first, then
    # merge only the fields the user asked to change.
    is_modify = intent == "modify" or _is_modify_request(text)
    if is_modify and not state.get("modifying_reservation_id") and not state["details"]:
        reservation_id = rid_match.group(0) if rid_match else state.get("last_reservation_id")
        if not reservation_id:
            return {"reply":"Please provide the reservation ID you want to change (for example RB-1234ABCD).",
                    "status":"needs_reservation_id"}
        record = _load_reservation_for_modification(state, reservation_id)
        if record is None:
            return {"reply":f"I couldn't find reservation {reservation_id}. Please check the ID.", "status":"not_found"}
        if record is False:
            return {"reply":f"Reservation {reservation_id} is not active and cannot be changed.", "status":"not_modifiable"}
        if not any(field in entities for field in REQUIRED):
            return {"reply":"What would you like to change? You can update the party size, date, time, seating preference, or booking name.",
                    "status":"collecting", "intent":"modify",
                    "collected":deepcopy(state["details"])}

    # After the name prompt, accept a plain answer such as "Priya Shah".
    if (_missing(state["details"]) == ["customer_name"]
            and "customer_name" not in entities and _is_booking_name(text)):
        entities["customer_name"] = text.strip()

    if intent == "greeting":
        return {"reply":"Hello! I can book, check, modify, or cancel a restaurant table. Tell me your party size, date, time and seating preference.",
                "intent":intent,"status":"greeting"}

    # Modify intent starts with current state if one exists; if a reservation ID is supplied,
    # ask for a fresh desired booking specification in this Phase-I mock.
    if intent == "modify" and not state["details"]:
        state["intent"] = "modify"
    elif intent in {"book","availability"} and not state["details"]:
        state["intent"] = intent

    entities.pop("_correction",None)
    if entities:
        state["details"].update(entities)

    # If user says "make it Friday instead" and only date is extracted, preserve other fields.
    errors = validate_details(state["details"])
    if errors:
        field = next(iter(errors))
        state["details"].pop(field,None)
        return {"reply":errors[field],"status":"invalid","field":field}

    missing = _missing(state["details"])
    if missing:
        field = missing[0]
        return {"reply":FIELD_QUESTIONS[field],"status":"collecting","missing":missing,
                "intent":state["intent"],"collected":deepcopy(state["details"])}

    modifying_id = state.get("modifying_reservation_id")
    tables = lookup(state["details"], modifying_id)
    if not tables:
        alternatives = find_alternatives(state["details"], exclude_reservation_id=modifying_id)
        state["alternatives"] = alternatives
        if alternatives:
            readable = ", ".join(alternatives)
            return {"reply":f"No matching table is available at {state['details']['booking_time']}. Nearby available times are {readable}. Which time would you prefer?",
                    "status":"unavailable","alternatives":alternatives}
        return {"reply":"No table or nearby time is available for those details. Please change the date, time, party size, or seating preference.",
                "status":"no_alternatives"}

    state["candidate_tables"] = tables
    state["status"] = "awaiting_confirmation"
    chosen = tables[0]
    return {"reply":f"I found table {chosen['table_id']} (capacity {chosen['capacity']}). Please confirm: {_summary(state['details'],chosen)}. Reply yes or no.",
            "status":"awaiting_confirmation","booking_details":deepcopy(state["details"]),
            "candidate_table":chosen}
