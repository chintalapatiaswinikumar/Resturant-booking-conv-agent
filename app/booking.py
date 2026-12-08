"""Booking domain rules: validation, availability lookup, alternatives and writes."""
import re
from datetime import date, datetime, timedelta
from uuid import uuid4
from app.database import find_available_tables, create_reservation, update_reservation
from app.seating import normalize_seating_preference

REQUIRED = ["party_size","booking_date","booking_time","seating_preference","customer_name"]

def validate_details(d):
    errors = {}
    if "seating_preference" in d:
        d["seating_preference"] = normalize_seating_preference(d["seating_preference"])
    if "party_size" in d and not (isinstance(d["party_size"],int) and 1 <= d["party_size"] <= 12):
        errors["party_size"] = "Party size must be between 1 and 12."
    if "booking_date" in d:
        try:
            day = date.fromisoformat(d["booking_date"])
            if day < date.today(): errors["booking_date"] = "Please choose today or a future date."
        except ValueError:
            errors["booking_date"] = "Date must be a valid date."
    if "booking_time" in d:
        try:
            tm = datetime.strptime(d["booking_time"],"%H:%M").time()
            if not (datetime.strptime("10:00","%H:%M").time() <= tm <= datetime.strptime("22:00","%H:%M").time()):
                errors["booking_time"] = "Restaurant booking hours are 10:00–22:00."
        except ValueError:
            errors["booking_time"] = "Time must use HH:MM format."
    if "seating_preference" in d and d["seating_preference"] not in {"indoor","outdoor","window","any"}:
        errors["seating_preference"] = "Choose indoor, outdoor, window, or any seating."
    if "customer_name" in d:
        if not isinstance(d["customer_name"], str) or not re.fullmatch(r"[A-Za-z][A-Za-z .'-]{0,79}", d["customer_name"].strip()):
            errors["customer_name"] = "Please provide a valid booking name."
        else:
            d["customer_name"] = d["customer_name"].strip()
    return errors

def lookup(d, exclude_reservation_id=None):
    seating = normalize_seating_preference(d["seating_preference"])
    return find_available_tables(d["party_size"],d["booking_date"],d["booking_time"],seating,
                                 exclude_reservation_id)

def find_alternatives(d, limit=3, exclude_reservation_id=None):
    base = datetime.strptime(d["booking_time"],"%H:%M")
    candidates = []
    for minutes in (-60,60,120,-120):
        candidate = (base+timedelta(minutes=minutes)).strftime("%H:%M")
        trial = dict(d,booking_time=candidate)
        if not validate_details(trial) and lookup(trial, exclude_reservation_id):
            candidates.append(candidate)
        if len(candidates) >= limit: break
    return candidates

def confirm(d, table):
    reservation_id = "RB-" + uuid4().hex[:8].upper()
    payload = dict(d, reservation_id=reservation_id)
    create_reservation(payload,table["table_id"])
    return reservation_id

def modify(reservation_id, details, table):
    return update_reservation(reservation_id, details, table["table_id"])
