from __future__ import annotations

import os

from dotenv import load_dotenv
from openai import OpenAI

from app.knowledge_base import format_sources_for_prompt

load_dotenv()


SYSTEM_PROMPT = """
You are a helpful customer support assistant for a freelance software developer.

Rules:
- Answer in a professional, concise and friendly tone.
- Use the provided business knowledge base.
- If the knowledge base does not contain the answer, say that you can take the request and ask for more details.
- Do not invent prices, deadlines or policies.
- Encourage the user to book a short discovery call when appropriate.
""".strip()


def fallback_answer(message: str, sources: list[dict[str, str]]) -> str:
    """
    Deterministic fallback used when OPENAI_API_KEY is not configured.

    This makes the project runnable by recruiters or clients without needing
    an API key, while still showing the full OpenAI integration in code.
    """
    source_text = " ".join(source["content"] for source in sources)

    if "price" in message.lower() or "cost" in message.lower() or "precio" in message.lower():
        return "Our automation packages start at 300 EUR. APIs usually start at 600 EUR and AI chatbot prototypes at 900 EUR. Final pricing depends on project complexity."

    if "time" in message.lower() or "deadline" in message.lower() or "cuánto" in message.lower():
        return "Small automations usually take 2 to 5 business days. APIs and chatbot prototypes usually take 5 to 10 business days."

    return (
        "I can help with Python automations, web scraping, FastAPI backends, "
        "reporting workflows and AI chatbot prototypes. Share a few details about "
        "your workflow and I can suggest the best next step."
    )


def generate_answer(message: str, sources: list[dict[str, str]]) -> tuple[str, bool]:
    api_key = os.getenv("OPENAI_API_KEY")
    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    if not api_key or api_key == "your_api_key_here":
        return fallback_answer(message, sources), False

    client = OpenAI(api_key=api_key)

    kb_context = format_sources_for_prompt(sources)

    response = client.responses.create(
        model=model,
        input=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT,
            },
            {
                "role": "user",
                "content": (
                    f"Business knowledge base:\n{kb_context}\n\n"
                    f"Customer question:\n{message}"
                ),
            },
        ],
    )

    return response.output_text, True
