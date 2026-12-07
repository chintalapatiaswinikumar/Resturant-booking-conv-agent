# Restaurant Table Booking Assistant — NLP POC (Group 179)

A small, runnable proof of concept for the Conversational AI assignment. It uses:
- **TF-IDF + Logistic Regression** for intent classification (book, availability, modify, cancel, greeting).
- **NLP entity extraction** using text patterns for party size, date, time and seating preference.
- A Python dialogue manager to retain details across turns and ask for missing fields.
- SQLite as a **mock** reservation store, with a seeded unavailable slot.
- FastAPI backend and Streamlit chat interface.

No LLM is used. Availability and reservation writes are simulated locally; this does not contact a real restaurant.

## 1. Setup

Use Python 3.10 or 3.11.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
```

## 2. Run the application

Open two terminals from the project root.

Terminal 1 — API:
```bash
uvicorn app.api:app --reload
```

Terminal 2 — chat UI:
```bash
streamlit run app/ui.py
```

Open the Streamlit URL shown in the terminal (usually http://localhost:8501).

## 3. Try these conversations

**A. Complete booking**
- `Book a table for 4 tomorrow at 7 pm by the window`
- `yes`

**B. Multi-turn missing information**
- `I want to book a table for 3`
- Reply with date, e.g. `tomorrow`
- Reply with time, e.g. `8 pm`
- Reply with seating, e.g. `indoor`
- `yes`

**C. Unavailable slot**
- `Book a table for 4 today at 7 pm by the window`
- The demo database seeds this slot as unavailable. Choose one of the suggested alternative times by sending it with the `HH:MM` format, then confirm.

**D. Correction**
- `Book a table for 2 tomorrow at 6 pm indoor`
- If asked to confirm, say `no`; start a new request with the corrected details. (Inline corrections while awaiting confirmation are a planned extension.)

**E. Negative confirmation**
- Start a valid booking and reply `no`. No reservation should be written.

## 4. Run tests

```bash
pytest -q
```

## 5. API test

```bash
curl -X POST http://localhost:8000/chat ^
  -H "Content-Type: application/json" ^
  -d "{\"session_id\":\"demo-1\",\"message\":\"Book a table for 2 tomorrow at 8 pm indoor\"}"
```

On Linux/macOS, replace `^` with `\` for line continuation.

## 6. Project layout

```text
restaurant_booking_nlp_poc/
├── app/
│   ├── nlp.py       # intent classification + entity extraction
│   ├── service.py   # dialogue state + mock booking logic
│   ├── api.py       # FastAPI endpoints
│   └── ui.py        # Streamlit chat UI
├── tests/
├── requirements.txt
└── README.md
```

## 7. Current POC limitations

- Date extraction currently supports today, tomorrow and YYYY-MM-DD.
- Time extraction supports 12-hour times such as 7 pm and noon/midnight.
- Seating supports indoor, outdoor and window.
- The demo uses one seeded conflict to demonstrate alternatives.
- Modify/cancel intents are classified but their full backend workflows are not implemented.
- Session state is in memory; restarting the API clears conversation state.
- Add more training examples and evaluation metrics before treating the intent classifier as final.

## Suggested group split (confirm among the four members)

1. NLP: expand intent training data and entity extraction; measure precision/recall.
2. Dialogue manager: state handling, missing fields, corrections and confirmation.
3. Mock backend: SQLite schema, availability, alternatives and reservation writes.
4. API/UI/testing: FastAPI, Streamlit, scenario tests, README and demo evidence.

All members should understand the full pipeline and be able to run the project.
