from __future__ import annotations

import json
from pathlib import Path

KB_PATH = Path(__file__).resolve().parent.parent / "data" / "knowledge_base.json"

_kb_cache: list[dict[str, str]] | None = None


def load_knowledge_base() -> list[dict[str, str]]:
    global _kb_cache
    if _kb_cache is None:
        with KB_PATH.open("r", encoding="utf-8") as file:
            _kb_cache = json.load(file)
    return _kb_cache


def find_relevant_sources(question: str, limit: int = 3) -> list[dict[str, str]]:
    """
    Lightweight keyword retrieval.

    This keeps the project simple and transparent for a portfolio demo.
    In a real client project, this could be replaced with embeddings,
    a vector database, or OpenAI file search.
    """
    question_terms = {
        word.strip(".,?!:;()[]{}").lower()
        for word in question.split()
        if len(word.strip(".,?!:;()[]{}")) > 2
    }

    scored: list[tuple[int, dict[str, str]]] = []
    items = load_knowledge_base()

    for item in items:
        haystack = f"{item['title']} {item['content']}".lower()
        score = sum(1 for term in question_terms if term in haystack)
        scored.append((score, item))

    scored.sort(key=lambda pair: pair[0], reverse=True)

    relevant = [item for score, item in scored if score > 0][:limit]
    if relevant:
        return relevant

    return items[:limit]


def format_sources_for_prompt(sources: list[dict[str, str]]) -> str:
    return "\n".join(
        f"- {source['title']}: {source['content']}" for source in sources
    )
