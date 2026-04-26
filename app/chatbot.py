from __future__ import annotations

import logging
import os

from dotenv import load_dotenv
from openai import APIConnectionError, APITimeoutError, OpenAI, RateLimitError

from app.knowledge_base import format_sources_for_prompt

logger = logging.getLogger(__name__)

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


def fallback_answer(message: str, _sources: list[dict[str, str]]) -> str:
    """
    Deterministic fallback when there is no API key, or when OpenAI returns
    quota/rate-limit errors, timeouts or connection failures.
    """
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

    try:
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
    except (RateLimitError, APIConnectionError, APITimeoutError) as exc:
        logger.warning("OpenAI unavailable (%s); using deterministic fallback.", exc.__class__.__name__)
        return fallback_answer(message, sources), False

    return response.output_text, True
