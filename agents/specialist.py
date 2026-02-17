from __future__ import annotations

from pathlib import PurePath
from typing import Any

import requests


OLLAMA_GENERATE_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3"


def answer_with_context(question: str, context: list[dict[str, str]]) -> dict[str, Any]:
    """
    Call a local Ollama model to answer a question using ONLY the provided context.

    context:
        [
          {"content": "...", "source": "file.md"},
          ...
        ]
    """
    pairs = {
        (
            PurePath(c.get("source", "").strip()).name,
            int(c["paragraph"]),
        )
        for c in (context or [])
        if c.get("source") is not None and "paragraph" in c
    }
    sources = [
        f"{filename} (paragraph {paragraph})"
        for filename, paragraph in sorted(pairs, key=lambda x: (x[0], x[1]))
    ]
    combined_context = "\n\n".join(
        f"[Source: {c.get('source', 'unknown')}]\n{c.get('content', '')}".strip()
        for c in (context or [])
        if c.get("content")
    ).strip()

    system_msg = 'You are a technical analyst. Answer only using the provided context.'
    full_prompt = (
        f"System:\n{system_msg}\n\n"
        f"User:\n"
        f"Question: {question}\n\n"
        f"Context:\n{combined_context}\n"
    )

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": full_prompt,
        "stream": False,
    }

    resp = requests.post(OLLAMA_GENERATE_URL, json=payload, timeout=60)
    resp.raise_for_status()
    data = resp.json()

    # Ollama returns a "response" field for /api/generate.
    answer = (data.get("response") or "").strip()

    return {"answer": answer, "sources": sources}


