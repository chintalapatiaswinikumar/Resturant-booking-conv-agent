"""Pure-NLP layer: TF-IDF intent classifier plus deterministic entity extraction."""
import re
from datetime import date, timedelta
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from app.seating import normalize_seating_preference

EXAMPLES = [
    ("I want to book a table", "book"), ("reserve a restaurant table", "book"),
    ("make a dinner reservation", "book"), ("please book dinner for four", "book"),
    ("check table availability", "availability"), ("is a table free at seven", "availability"),
    ("show me available slots", "availability"), ("what times are open", "availability"),
    ("change my booking", "modify"), ("move my reservation to another time", "modify"),
    ("make it Friday instead", "modify"), ("change the party size", "modify"),
    ("cancel my reservation", "cancel"), ("delete the table booking", "cancel"),
    ("I need to cancel", "cancel"), ("hello", "greeting"), ("hi there", "greeting"),
    ("thanks", "other"), ("what can you do", "other"),
]
MODEL = Pipeline([
    ("tfidf", TfidfVectorizer(ngram_range=(1, 2), strip_accents="unicode")),
    ("classifier", LogisticRegression(max_iter=1200, class_weight="balanced")),
])
MODEL.fit([x[0] for x in EXAMPLES], [x[1] for x in EXAMPLES])

NUMBER_WORDS = {
    "one":1, "two":2, "three":3, "four":4, "five":5, "six":6,
    "seven":7, "eight":8, "nine":9, "ten":10, "eleven":11, "twelve":12
}
NUM = r"(?:\d{1,2}|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)"

def detect_intent(text: str) -> str:
    return str(MODEL.predict([text])[0])

def _number(value: str) -> int:
    return int(value) if value.isdigit() else NUMBER_WORDS[value]

def extract_entities(text: str) -> dict:
    """Extract booking fields; supports full requests and short follow-up answers."""
    t = text.lower().strip()
    entities = {}

    party = re.search(
        rf"\b(?:for|party\s+of|table\s+for|part(?:y)?\s*size|size|to)\s*({NUM})\b|\b({NUM})\s*(?:people|persons|guests)\b",
        t
    )
    if party:
        entities["party_size"] = _number(next(g for g in party.groups() if g))
    else:
        # A bare response such as 'five' or '5' is a valid party-size candidate.
        bare = re.fullmatch(rf"\s*({NUM})\s*(?:people|persons|guests)?\s*", t)
        if bare:
            entities["party_size"] = _number(bare.group(1))

    name_match = re.search(
        r"\b(?:my\s+name|booking\s+name|customer\s+name)\s+is\s+"
        r"([A-Za-z]+(?:[ '-][A-Za-z]+){0,3})",
        text,
        re.IGNORECASE,
    )
    if name_match:
        entities["customer_name"] = name_match.group(1).strip()
    else:
        name_change = re.search(
            r"\b(?:change|set|update)\s+(?:my\s+)?(?:booking\s+)?name\s+(?:to)\s+"
            r"([A-Za-z]+(?:[ '-][A-Za-z]+){0,3})", text, re.IGNORECASE)
        if name_change:
            entities["customer_name"] = name_change.group(1).strip()

    time_match = re.search(r"\b(1[0-2]|0?[1-9])(?::([0-5]\d))?\s*(am|pm)\b", t)
    if time_match:
        hour, minute, period = int(time_match.group(1)), int(time_match.group(2) or 0), time_match.group(3)
        if period == "pm" and hour != 12: hour += 12
        if period == "am" and hour == 12: hour = 0
        entities["booking_time"] = f"{hour:02d}:{minute:02d}"
    elif "noon" in t:
        entities["booking_time"] = "12:00"
    elif "midnight" in t:
        entities["booking_time"] = "00:00"
    else:
        twenty_four = re.search(r"\b([01]\d|2[0-3]):([0-5]\d)\b", t)
        if twenty_four:
            entities["booking_time"] = f"{int(twenty_four.group(1)):02d}:{twenty_four.group(2)}"

    if "day after tomorrow" in t:
        entities["booking_date"] = (date.today() + timedelta(days=2)).isoformat()
    elif "tomorrow" in t:
        entities["booking_date"] = (date.today() + timedelta(days=1)).isoformat()
    elif "today" in t or "tonight" in t:
        entities["booking_date"] = date.today().isoformat()
    else:
        iso = re.search(r"\b(20\d{2}-\d{2}-\d{2})\b", t)
        if iso:
            entities["booking_date"] = iso.group(1)
        else:
            # Weekday support; next occurrence, never silently use a past date.
            weekdays = ["monday","tuesday","wednesday","thursday","friday","saturday","sunday"]
            for idx, day in enumerate(weekdays):
                if re.search(rf"\b{day}\b", t):
                    delta = (idx - date.today().weekday()) % 7 or 7
                    entities["booking_date"] = (date.today()+timedelta(days=delta)).isoformat()
                    break

    # Keep matching phrases in a full request, while accepting a standalone
    # reply such as "In door" or "anyseating" on the next dialogue turn.
    seating_phrases = [
        (r"\b(?:by\s+the\s+)?window\b", "window"),
        (r"\b(?:out\s*door|outside|patio|open\s*air)\b", "outdoor"),
        (r"\b(?:in\s*door|inside)\b", "indoor"),
        (r"\bany\s*(?:seating)?\b", "any"),
    ]
    for pattern, preference in seating_phrases:
        if re.search(pattern, t):
            entities["seating_preference"] = normalize_seating_preference(preference)
            break

    # Explicit correction markers are interpreted by the dialogue manager.
    if re.search(r"\b(instead|actually|make it|change to|rather)\b", t):
        entities["_correction"] = True
    return entities
