from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.models import platform
from app.db.session import engine, get_db
from app.services.schema_service import get_llm_schema_context

app = FastAPI(title="Pulse-BI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health_check():
    return {"status": "ok", "message": "Pulse-BI backend is online!"}

@app.get("/schema-context")
def check_schema_context(db: Session = Depends(get_db)):
    """Testing endpoint to see exactly what the AI will read."""
    ai_text = get_llm_schema_context(db)
    return {"ai_prompt_text": ai_text}

