# Architecture and design — Group 179

## High-level architecture

```mermaid
flowchart LR
  U[Customer] --> UI[Streamlit chat UI]
  UI --> API[FastAPI /chat]
  API --> PRE[Text preprocessing]
  PRE --> NLP[TF-IDF intent classifier + entity extraction]
  NLP --> DM[Dialogue manager + session state]
  DM --> VAL[Validation rules]
  VAL --> BOOK[Booking service]
  BOOK --> DB[(SQLite mock tables and reservations)]
  BOOK --> ALT[Alternative slot finder]
  DB --> BOOK
  BOOK --> RESP[Response formatter]
  ALT --> RESP
  RESP --> API
  API --> UI
```

## Turn-level pipeline

```mermaid
flowchart TD
  A[Receive message] --> B[Normalize text]
  B --> C[Predict intent and extract entities]
  C --> D[Merge extracted values into session state]
  D --> E{Required values complete?}
  E -- No --> F[Ask one targeted follow-up]
  E -- Yes --> G[Validate every field]
  G --> H{Valid?}
  H -- No --> I[Explain error and request correction]
  H -- Yes --> J[Look up mock table inventory]
  J --> K{Matching table?}
  K -- No --> L[Find nearby times]
  L --> M[Offer alternatives or ask for new details]
  K -- Yes --> N[Present booking summary and ask confirmation]
  N --> O{User confirms?}
  O -- No --> P[Discard pending request]
  O -- Yes --> Q[Write reservation to SQLite]
  Q --> R[Return actual reservation ID and summary]
```

## Modules and interfaces

| Module | Main functions | Responsibility |
|---|---|---|
| `app/nlp.py` | `detect_intent`, `extract_entities` | Text normalization, intent and slot extraction |
| `app/dialogue.py` | `process_message` | Conversation state, follow-ups, correction, confirmation |
| `app/booking.py` | `validate_details`, `lookup`, `find_alternatives`, `confirm` | Business rules and booking workflow |
| `app/database.py` | `find_available_tables`, `create_reservation`, `get_reservation`, `cancel_reservation` | Mock backend lookup/write |
| `app/api.py` | `chat`, `health`, `reservations` | Callable HTTP interface |
| `app/ui.py` | Streamlit chat | User-facing interface |

## Conversation state

Each `session_id` stores:
- `intent`
- `details`: `party_size`, `booking_date`, `booking_time`, `seating_preference`
- `status`: collecting / awaiting confirmation / completed
- `candidate_tables`
- `alternatives`

The session state is in process memory for Phase I. SQLite persists reservations. Restarting the API clears in-memory conversation state; it does not erase confirmed reservation rows.

## Technology decision table

| Choice | Why used | Trade-off |
|---|---|---|
| TF-IDF + Logistic Regression | Lightweight supervised intent classifier; easy to inspect and reproduce | Small training set; limited generalization |
| Regex/rule-assisted entity extraction | Deterministic extraction for fixed booking slots and numeric follow-ups | Does not cover every natural-language expression |
| Python dialogue manager | Explicit and testable multi-turn state transitions | Session state is process-local |
| FastAPI | Typed callable API and interactive Swagger docs | Requires API process to be running |
| Streamlit | Quick chat UI for demonstration | Not a production frontend |
| SQLite | Local, reproducible mock backend | Single-machine demo, not production concurrency |
| Pytest | Automated repeatable scenario and edge testing | Tests do not replace live demo evidence |

## NLP method

Intent model: scikit-learn `TfidfVectorizer(ngram_range=(1,2))` + `LogisticRegression(class_weight="balanced")`. The small, authored example set covers booking, availability, modification, cancellation, greeting and other. Entity extraction uses transparent patterns for party size, date, time and seating. The POC deliberately avoids LLMs.

## Data flow and safety

Synthetic table inventory and mock reservations only. The service checks actual SQLite rows before presenting availability, asks for explicit confirmation, then performs the write and returns the generated reservation ID. It never claims a booking was made before the database write succeeds.
