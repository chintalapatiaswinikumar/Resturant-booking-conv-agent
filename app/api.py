from fastapi import FastAPI
from pydantic import BaseModel
from app.service import process_message, seed_demo_data

app = FastAPI(title="Restaurant Booking NLP POC", version="1.0")

class ChatRequest(BaseModel):
    session_id: str
    message: str

@app.on_event("startup")
def startup():
    seed_demo_data()

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/chat")
def chat(req: ChatRequest):
    return process_message(req.session_id, req.message)
