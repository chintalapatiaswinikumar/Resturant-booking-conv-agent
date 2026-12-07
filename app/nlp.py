"""NLP layer: TF-IDF intent classification + rule-assisted entity extraction."""
import re
from datetime import date, timedelta
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

TRAINING = [
    ("book a table", "book"), ("I want to reserve a table", "book"),
    ("make a restaurant reservation", "book"), ("please book dinner for four", "book"),
    ("check if a table is available", "availability"), ("is there a table free tonight", "availability"),
    ("what times are available", "availability"), ("show me open slots", "availability"),
    ("change my reservation", "modify"), ("update the booking time", "modify"),
    ("I need to modify my table booking", "modify"),
    ("cancel my reservation", "cancel"), ("please cancel the booking", "cancel"),
    ("remove my table reservation", "cancel"), ("hello", "greeting"), ("hi there", "greeting"),
]
intent_model = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), lowercase=True)),
    ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
])
intent_model.fit([x[0] for x in TRAINING], [x[1] for x in TRAINING])

def detect_intent(text: str) -> str:
    return str(intent_model.predict([text])[0])

def extract_entities(text: str) -> dict:
    """Extract booking fields from natural-language text."""
    t = text.lower()
    out = {}

    party = re.search(r"\b(?:for|party of|table for)\s*(\d{1,2})\b|\b(\d{1,2})\s*(?:people|persons|guests)\b", t)
    if party:
        out["party_size"] = int(next(g for g in party.groups() if g))

    time_match = re.search(r"\b(1[0-2]|0?[1-9])(?::([0-5]\d))?\s*(am|pm)\b", t)
    time_24 = re.search(r"\b([01]?[0-9]|2[0-3]):([0-5]\d)\b", t)
    if time_match:
        hour = int(time_match.group(1))
        minute = int(time_match.group(2) or 0)
        meridiem = time_match.group(3)
        if meridiem == "pm" and hour != 12: hour += 12
        if meridiem == "am" and hour == 12: hour = 0
        out["booking_time"] = f"{hour:02d}:{minute:02d}"
    elif time_24:
        out["booking_time"] = f"{int(time_24.group(1)):02d}:{time_24.group(2)}"
    elif "noon" in t:
        out["booking_time"] = "12:00"
    elif "midnight" in t:
        out["booking_time"] = "00:00"

    if "tomorrow" in t:
        out["booking_date"] = (date.today() + timedelta(days=1)).isoformat()
    elif "today" in t or "tonight" in t:
        out["booking_date"] = date.today().isoformat()
    else:
        d = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", t)
        if d: out["booking_date"] = d.group(1)

    if any(x in t for x in ["window", "by the window"]):
        out["seating_preference"] = "window"
    elif any(x in t for x in ["outdoor", "outside", "patio"]):
        out["seating_preference"] = "outdoor"
    elif any(x in t for x in ["indoor", "inside"]):
        out["seating_preference"] = "indoor"

    return out
