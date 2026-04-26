from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pathlib import Path

from app.chatbot import generate_answer
from app.knowledge_base import find_relevant_sources
from app.schemas import ChatRequest, ChatResponse, LeadRequest, LeadResponse, Source


def _personalize_answer(customer_name: str | None, answer: str) -> str:
    if not customer_name or not answer:
        return answer
    return f"Hi {customer_name}, {answer[0].lower()}{answer[1:]}"


def _cors_allow_origins() -> list[str]:
    raw = (os.getenv("CORS_ORIGINS") or "*").strip()
    origins = [part.strip() for part in raw.split(",") if part.strip()]
    return origins if origins else ["*"]


app = FastAPI(
    title="AI Customer Support Chatbot API",
    description=(
        "A portfolio-ready chatbot backend that answers customer questions using "
        "a local knowledge base and the OpenAI API."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_allow_origins(),
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/", tags=["Health"])
def health_check() -> dict[str, str]:
    return {
        "status": "ok",
        "message": "AI Customer Support Chatbot API is running. Visit /docs or /demo.",
    }


@app.post("/chat", response_model=ChatResponse, tags=["Chatbot"])
def chat(request: ChatRequest) -> ChatResponse:
    sources = find_relevant_sources(request.message)
    answer, used_openai = generate_answer(request.message, sources)
    answer = _personalize_answer(request.customer_name, answer)

    return ChatResponse(
        answer=answer,
        sources=[Source(**source) for source in sources],
        used_openai=used_openai,
    )


@app.post("/leads", response_model=LeadResponse, tags=["Leads"])
def capture_lead(request: LeadRequest) -> LeadResponse:
    # Portfolio demo: in a real project this could send an email,
    # save to a CRM, Google Sheets, Airtable or a database.
    return LeadResponse(
        status="received",
        message=(
            f"Thanks {request.name}. Your request has been received. "
            "I will review the details and follow up by email."
        ),
    )


@app.get("/demo", response_class=HTMLResponse, tags=["Demo"])
def demo_page() -> str:
    demo_file = Path(__file__).resolve().parent.parent / "frontend" / "index.html"
    return demo_file.read_text(encoding="utf-8")
