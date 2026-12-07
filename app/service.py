"""Conversation state and mock reservation backend."""
import sqlite3
import uuid
from pathlib import Path
from datetime import datetime, timedelta
from app.nlp import detect_intent, extract_entities

DB_PATH = Path(__file__).resolve().parent.parent / "restaurant.db"
REQUIRED = ["party_size", "booking_date", "booking_time", "seating_preference"]
SESSIONS = {}

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""CREATE TABLE IF NOT EXISTS reservations (
        reservation_id TEXT PRIMARY KEY, party_size INTEGER, booking_date TEXT,
        booking_time TEXT, seating_preference TEXT, status TEXT)""")
    return conn

def seed_demo_data():
    # Fixed demo conflicts: a 4-person window table is unavailable at 19:00 today.
    today = datetime.now().date().isoformat()
    conn = db()
    conn.execute("DELETE FROM reservations")
    conn.execute("INSERT INTO reservations VALUES (?, ?, ?, ?, ?, ?)",
                 ("DEMO-LOCK", 4, today, "19:00", "window", "CONFIRMED"))
    conn.commit()
    conn.close()

def available(details):
    conn = db()
    rows = conn.execute("""SELECT COUNT(*) FROM reservations
        WHERE booking_date=? AND booking_time=? AND seating_preference=?
        AND status='CONFIRMED' AND party_size>=?""",
        (details["booking_date"], details["booking_time"],
         details["seating_preference"], details["party_size"])).fetchone()[0]
    conn.close()
    return rows == 0

def alternatives(details):
    base = datetime.strptime(details["booking_time"], "%H:%M")
    options = []
    for offset in (-60, 60, 120):
        candidate = (base + timedelta(minutes=offset)).strftime("%H:%M")
        if candidate != details["booking_time"]:
            trial = dict(details, booking_time=candidate)
            if available(trial): options.append(candidate)
        if len(options) == 2: break
    return options

def save(details):
    rid = "RB-" + uuid.uuid4().hex[:8].upper()
    conn = db()
    conn.execute("INSERT INTO reservations VALUES (?, ?, ?, ?, ?, ?)",
        (rid, details["party_size"], details["booking_date"], details["booking_time"],
         details["seating_preference"], "CONFIRMED"))
    conn.commit()
    conn.close()
    return rid

def process_message(session_id: str, message: str):
    state = SESSIONS.setdefault(session_id, {"details": {}, "awaiting_confirmation": False})
    text = message.strip()
    low = text.lower()

    if state["awaiting_confirmation"]:
        if low in {"yes", "y", "confirm", "confirm it", "please confirm"}:
            rid = save(state["details"])
            state["awaiting_confirmation"] = False
            state["details"] = {}
            return {"reply": f"Your reservation is confirmed. Reservation ID: {rid}", "status": "confirmed"}
        if low in {"no", "n", "cancel", "don't"}:
            state["awaiting_confirmation"] = False
            state["details"] = {}
            return {"reply": "No reservation was created. What would you like to do next?", "status": "not_booked"}
        return {"reply": "Please reply yes to confirm or no to cancel.", "status": "awaiting_confirmation"}

    intent = detect_intent(text)
    if intent == "greeting":
        return {"reply": "Hello! I can help you book a restaurant table. How many guests, what date and time, and what seating do you prefer?", "intent": intent}

    if intent == "cancel":
        return {"reply": "This POC supports cancellation intent detection, but cancellation by reservation ID is not implemented yet.", "intent": intent}

    state["details"].update(extract_entities(text))
    details = state["details"]

    missing = [field for field in REQUIRED if field not in details]
    if missing:
        prompts = {
            "party_size": "How many guests will be dining?",
            "booking_date": "What date would you like? You can say today, tomorrow, or YYYY-MM-DD.",
            "booking_time": "What time would you prefer? For example, 7:00 pm.",
            "seating_preference": "Would you prefer indoor, outdoor, or window seating?"
        }
        return {"reply": prompts[missing[0]], "intent": intent, "missing": missing}

    if not (1 <= details["party_size"] <= 12):
        details.pop("party_size")
        return {"reply": "Please choose a party size between 1 and 12 guests.", "status": "invalid"}

    if details["seating_preference"] not in {"indoor", "outdoor", "window"}:
        details.pop("seating_preference")
        return {"reply": "Please choose indoor, outdoor, or window seating.", "status": "invalid"}

    if not available(details):
        slots = alternatives(details)
        if slots:
            return {"reply": f"That slot is unavailable. I can offer {', '.join(slots)} instead. Reply with a preferred time (for example, {slots[0]} in 24-hour format).",
                    "status": "unavailable", "alternatives": slots}
        return {"reply": "Sorry, that slot is unavailable and I found no nearby alternatives. Please try another time.", "status": "unavailable"}

    state["awaiting_confirmation"] = True
    return {"reply": f"Please confirm: {details['party_size']} guests, {details['booking_date']} at {details['booking_time']}, {details['seating_preference']} seating. Reply yes or no.",
            "status": "awaiting_confirmation", "booking_details": details}
