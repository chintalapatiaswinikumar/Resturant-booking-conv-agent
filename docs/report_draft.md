# Assignment 1 — Conversational AI
## Restaurant Table Booking Assistant — Group 179
**Phase I — Core Implementation**

> Draft report scaffold. Replace every bracketed placeholder and verify all implementation claims, outputs, screenshots, tests, links and member contributions before submission.

## Cover page
- Course: Conversational AI (S1-26_AIMLCZG521)
- Assignment: Assignment 1 — Phase I
- Group: 179
- Project: Restaurant Table Booking Assistant
- Member 1: [Full name] | Registration No.: [ ]
- Member 2: [Full name] | Registration No.: [ ]
- Member 3: [Full name] | Registration No.: [ ]
- Member 4: [Full name] | Registration No.: [ ]
- GitHub repository: [URL]
- Microsoft Stream recording: [institutional-access URL]

## Abstract
This project implements an NLP-based task-oriented conversational assistant for restaurant table booking. It collects party size, date, time and seating preference from natural-language messages, maintains context across turns, validates details, checks a synthetic SQLite table inventory, offers nearby times when the requested slot is unavailable, and creates a mock reservation only after explicit confirmation. The application uses a TF-IDF and Logistic Regression intent classifier, rule-assisted entity extraction, a Python dialogue manager, FastAPI, Streamlit and SQLite. All data and backend actions are synthetic and local.

## 1. Problem definition
Customers may need several turns to provide party size, date, time and seating preference. A conversational interface lets them provide details together or incrementally, correct earlier answers, and receive an availability-backed booking outcome.

**Target users:** people making a restaurant table reservation through a chat interface.

**Benefits:** reduced form-filling, natural-language input, context retention, validation, alternatives and a verifiable mock reservation ID.

**In scope:** booking intent; party size/date/time/seating extraction; multi-turn state; validation; mock table lookup; alternative slots; correction; confirmation; reservation write; cancellation of a known synthetic reservation; error handling.

**Out of scope:** real restaurant APIs, payments, real customer data, SMS/email, production deployment and multi-agent planning.

## 2. Objectives and success criteria
1. Extract the required four booking fields from one or more messages.
2. Ask for missing values and retain short answers such as `five`.
3. Reject invalid party sizes and times outside 10:00–22:00.
4. Check mock table capacity and seating preference.
5. Offer nearby slots when a requested slot is unavailable.
6. Apply corrections and re-run validation/availability.
7. Write a reservation only after explicit confirmation and return its actual ID.

Measure: field extraction exact-match rate; intent accuracy on a held-out set; completion rate across the five scenarios; invalid-input rejection rate; confirmation/write correctness; alternative-slot correctness. Report measured values only after running a documented test set.

## 3. Functional requirements
- FR1: detect booking, availability, modification, cancellation and greeting intents.
- FR2: extract party size, date, time and seating preference.
- FR3: preserve conversation state by session.
- FR4: ask targeted questions for missing values.
- FR5: validate all collected values.
- FR6: look up mock table inventory.
- FR7: suggest nearby available times.
- FR8: apply corrections and re-check availability.
- FR9: request confirmation before writing/cancelling.
- FR10: return the actual operation result and summary.
- FR11: handle invalid, unavailable and unknown-reference cases.

## 4. Five conversational use cases

| ID | Goal and user input | Expected system action | Expected response / success condition |
|---|---|---|---|
| UC-01 | `Book a table for 4 tomorrow at 7 pm by the window` | Extract all slots; query mock inventory | Show available table; after `yes`, write reservation and return ID |
| UC-02 | `I want to book a table`; then `five` | Ask for missing slots; merge short answer into state | Party size remains 5; ask only for next missing field |
| UC-03 | Request today's 7 pm window table for 4 | Find occupied slot; query nearby times | Offer available alternatives; no write until user chooses and confirms |
| UC-04 | Start booking, then `Make it Friday instead` | Update date while preserving other fields; revalidate and recheck | Updated summary reflects Friday; old date is not used |
| UC-05 | Cancel a confirmed reservation by its returned ID | Retrieve record; ask confirmation; update status after yes | Cancellation result is truthful and record status becomes CANCELLED |

## 5. Architecture and design
See `architecture.md`. The implementation pipeline is Streamlit → FastAPI → NLP → dialogue state → validation → SQLite availability lookup → alternative finder / confirmation → reservation write → response.

## 6. Implementation
- NLP: `app/nlp.py`
- Dialogue state: `app/dialogue.py`
- Booking rules: `app/booking.py`
- Mock data persistence: `app/database.py`
- API: `app/api.py`
- UI: `app/ui.py`

Insert genuine screenshots:
- [Screenshot 1: application started]
- [Screenshot 2: multi-turn collection and short answer `five`]
- [Screenshot 3: unavailable slot and alternatives]
- [Screenshot 4: correction and updated confirmation]
- [Screenshot 5: confirmed reservation ID and database/API result]

## 7. Conversation transcripts
Paste actual transcripts from your own run for UC-01 to UC-05. Do not use expected dialogue as actual evidence.

## 8. Testing and results
Run `pytest -v`. Record:
- Environment: [OS, Python version]
- Dependency versions: [pip freeze or requirements]
- Command: `pytest -v`
- Actual result: [passed/failed count and output]
- Date/time of run: [ ]
- Test table:

| Test | Expected result | Actual result | Evidence |
|---|---|---|---|
| Intent booking | `book` | [fill] | [log/screenshot] |
| Standalone party size | `five` → 5 | [fill] | [log] |
| Multi-turn booking | retains state | [fill] | [transcript] |
| Full booking + confirmation | reservation ID | [fill] | [DB/API] |
| Decline confirmation | no write | [fill] | [DB/API] |
| Unavailable slot | alternatives | [fill] | [transcript] |
| Correction | updates date and rechecks | [fill] | [transcript] |
| Invalid party size | rejects 20 | [fill] | [log] |
| Out-of-hours time | rejects 2 am | [fill] | [log] |
| Cancellation | status becomes CANCELLED | [fill] | [DB/API] |

## 9. Limitations
- Intent training examples are small and should be expanded and evaluated on a held-out set.
- Entity extraction is rule-assisted and supports a defined set of date/time expressions.
- Conversation state is in memory and is lost when the API process restarts.
- Mock table data is small and synthetic; no real restaurant integration or concurrent booking protection is claimed.
- Modify workflow is limited to correcting a pending booking; cancellation is supported by reservation ID.
- The app is a Phase I demonstration, not a production reservation service.

## 10. Proposed Phase II extensions
Improve NLP evaluation and coverage; persist conversation sessions; add concurrency-safe reservations; improve ambiguity resolution; add structured monitoring and security controls; evaluate robustness on a larger anonymized/synthetic conversation corpus.

## 11. Individual contribution matrix
| Member | Registration No. | Owned feature/module | Files/functions | Commit/PR evidence | Video timestamp | Demonstrated execution |
|---|---|---|---|---|---|---|
| Member 1 | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Member 2 | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Member 3 | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Member 4 | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

## 12. Video and repository
- GitHub repository: [URL]
- Phase I tag `assignment-1`: [commit hash / URL]
- Microsoft Stream recording (12–20 minutes): [URL]
- Faculty access tested: [yes/no]

## 13. AI assistance disclosure
Generative AI assistance was used to help scaffold code, documentation and test design. The group must review, understand, run, validate, modify and take ownership of all submitted work. Record any additional tools and assistance actually used.

## References
- [Add course/lecture sources actually consulted.]
- scikit-learn documentation: https://scikit-learn.org/
- FastAPI documentation: https://fastapi.tiangolo.com/
- Streamlit documentation: https://docs.streamlit.io/
- Python documentation: https://docs.python.org/3/
