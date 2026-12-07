import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from app.dialogue import process_message
from app.database import initialize_database, list_reservations
app = FastAPI(title="Group 179 Restaurant Booking Assistant", version="1.0.0")
logger = logging.getLogger(__name__)

class ChatRequest(BaseModel):
    session_id: str = Field(min_length=1)
    message: str = Field(min_length=1)

@app.on_event("startup")
def startup():
    initialize_database(reset_demo=False)

@app.get("/health")
def health():
    return {"status":"ok","project":"Group 179 Restaurant Booking Assistant"}

@app.post("/chat")
def chat(request: ChatRequest):
    try:
        return process_message(request.session_id,request.message)
    except Exception as exc:
        # Do not leak internals to the user; keep server logs useful for debugging.
        logger.exception("Chat request failed")
        raise HTTPException(status_code=500,detail="The booking service encountered an error. Please retry.") from exc

@app.get("/reservations")
def reservations():
    return {"reservations":list_reservations()}
