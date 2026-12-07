# Group 179 — Restaurant Table Booking Assistant (Phase I)

**Approach:** NLP-based task-oriented conversational assistant. The project does not use an LLM.
**Assignment basis:** Conversational AI Assignment 1, Phase I; Group 179 allocation.

The assistant collects party size, date/time and seating preference; checks mock table inventory; offers nearby times when full; asks for confirmation; and writes a verifiable reservation to SQLite.

## Requirements mapped to implementation

| Assignment requirement | Project evidence |
|---|---|
| Natural-language goal and multi-field extraction | `app/nlp.py` |
| Intent detection | TF-IDF + Logistic Regression in `app/nlp.py` |
| Multi-turn state and follow-up | `app/dialogue.py` |
| Missing/invalid value prompts | `app/dialogue.py`, `app/booking.py` |
| Corrections and re-check | `app/dialogue.py` |
| Mock lookup and write | `app/booking.py`, `app/database.py` |
| Confirmation before write | `app/dialogue.py` |
| Unavailable slot alternatives | `app/booking.py` |
| Errors and out-of-scope input | `app/dialogue.py`, `app/api.py` |
| Interface and callable API | `app/ui.py`, `app/api.py` |
| Seven or more functional/edge tests | `tests/` |

## 1. Local setup

Use Python 3.10 or 3.11. From the project root:

```bash
python -m venv .venv
```

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
```

Windows CMD:
```cmd
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install:
```bash
pip install -r requirements.txt
```

## 2. Start the application

Terminal 1 — API:
```bash
uvicorn app.api:app --reload
```

Terminal 2 — chat UI:
```bash
streamlit run app/ui.py
```

Open the Streamlit URL printed in the terminal, usually `http://localhost:8501`.
FastAPI Swagger UI: `http://127.0.0.1:8000/docs`.

## 3. Run automated tests

```bash
pytest -v
```

The tests use synthetic data and reset the local demo database before each test. Review the actual test output from your machine and record it in the report. Do not claim a test passed unless it actually ran and passed.

## 4. Five required demonstration scenarios

### UC-01 — Full booking request
`Book a table for 4 tomorrow at 7 pm by the window`
Expected: extract all fields, check mock inventory, offer a table and ask for confirmation. Reply `yes`; expect reservation ID.

### UC-02 — Missing information / multi-turn
`I want to book a table`
Expected: ask party size. Reply `five`; assistant should retain 5 and ask for date. Continue with `tomorrow`, `7 pm`, `indoor`, then confirm.

### UC-03 — Unavailable time and alternatives
`Book a table for 4 today at 7 pm window`
The demo database seeds two conflicting reservations covering today's 19:00 window-table inventory. Expected: nearby available times.

### UC-04 — User correction
`Book a table for 3 tomorrow at 6 pm indoor`
Then: `Make it Friday instead`
Expected: preserve party size/time/seating, update date, and re-check availability before asking for confirmation again.

### UC-05 — Cancel confirmed reservation
Create a booking and confirm it. Then send `cancel reservation RB-XXXXXXXX` using the real ID returned. Expected: retrieve matching reservation, ask confirmation, cancel only after `yes`.

## 5. Negative and edge cases
- Party size 20: reject because supported party size is 1–12.
- 2 am: reject because restaurant hours are 10:00–22:00.
- Unknown reservation ID: report no matching record.
- Declining confirmation: no reservation write.
- Blank input: request a message.
- Unavailable slot with no nearby alternatives: ask user to change details.

## 6. Mock data and reset

`data/restaurant.db` is created automatically. Ten synthetic tables are seeded. Demo reservations occupy all window-table inventory for a known slot (today, 19:00, window, party size 4) to demonstrate alternatives. No real restaurant inventory, customer data, payment, email or external service is used.

To reset the database, stop the API, delete `data/restaurant.db`, then restart the API. The app will seed tables; the demo conflict can be recreated by running:
```bash
python -c "from app.database import initialize_database; initialize_database(reset_demo=True)"
```

## 7. API example

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id":"demo-session","message":"Book a table for 4 tomorrow at 7 pm by the window"}'
```

Other endpoints:
- `GET /health`
- `GET /reservations`
- `POST /chat`

## 8. Architecture summary

User → Streamlit → FastAPI → NLP preprocessing/intent/entity extraction → dialogue manager/state → validation and booking service → SQLite mock inventory/reservations → response.

See `docs/architecture.md` and `docs/report_draft.md`.

## 9. Four-person ownership plan (must be agreed and evidenced by your group)

Suggested division only; replace placeholders with actual names, registration numbers, actual work, commits and video timestamps:
1. Member 1 — NLP: intent classification, entity extraction, NLP tests (`app/nlp.py`, `tests/test_nlp.py`).
2. Member 2 — Dialogue: state, follow-ups, corrections, confirmation (`app/dialogue.py`, dialogue tests).
3. Member 3 — Booking/database: validation, mock tables, alternatives, reservation writes (`app/booking.py`, `app/database.py`).
4. Member 4 — API/UI/integration: FastAPI, Streamlit, integration tests, README (`app/api.py`, `app/ui.py`).

Do not fabricate commits or claim another person's work. Each member must make meaningful commits and be able to explain and run their component.

## 10. Submission items still requiring your group

- Run and verify locally; fix any environment-specific issues.
- Use BITS Prayogshala for development/testing as instructed; capture genuine screenshots of your own execution.
- Create a GitHub repository, add faculty access, maintain readable commits, and create tag `assignment-1`.
- Fill in all four members' names, registration numbers, real module ownership, commit/PR links and video timestamps.
- Record a 12–20 minute screen-and-voice Microsoft Stream demo with all four members identified and each member explaining/running their module.
- Add the actual Stream link and GitHub link to the report.
- Review and adapt all report text; acknowledge meaningful AI assistance and cite sources.
