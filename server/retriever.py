from __future__ import annotations

from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

# -----------------------------
# Module-level cache (in memory)
# -----------------------------

_MODEL_NAME = "all-MiniLM-L6-v2"

_MODEL: SentenceTransformer | None = None
_INDEX: faiss.Index | None = None
_METADATA: list[dict[str, object]] = []


def _knowledge_base_dir() -> Path:
    # repo_root/knowledge_base (this file is repo_root/server/retriever.py)
    return Path(__file__).resolve().parent.parent / "knowledge_base"


def _load_markdown_files(kb_dir: Path) -> list[tuple[str, str]]:
    """
    Returns a list of (filename, content) for all .md files in kb_dir.
    """
    if not kb_dir.exists():
        return []

    md_paths = sorted(p for p in kb_dir.glob("*.md") if p.is_file())
    docs: list[tuple[str, str]] = []
    for p in md_paths:
        docs.append((p.name, p.read_text(encoding="utf-8", errors="ignore")))
    return docs


def _chunk_text(text: str, chunk_size: int = 250) -> list[str]:
    """
    Split text into ~chunk_size character chunks, preferring whitespace boundaries.
    """
    cleaned = " ".join(text.split())
    if not cleaned:
        return []

    chunks: list[str] = []
    i = 0
    n = len(cleaned)
    while i < n:
        end = min(i + chunk_size, n)
        if end < n:
            # try not to cut mid-word
            last_space = cleaned.rfind(" ", i, end)
            if last_space > i + int(chunk_size * 0.6):
                end = last_space
        chunk = cleaned[i:end].strip()
        if chunk:
            chunks.append(chunk)
        i = end
    return chunks


def _ensure_built() -> None:
    global _MODEL, _INDEX, _METADATA

    if _INDEX is not None:
        return

    kb_dir = _knowledge_base_dir()
    docs = _load_markdown_files(kb_dir)

    all_chunks: list[str] = []
    metadata: list[dict[str, object]] = []
    for filename, content in docs:
        paragraph_id = 1
        for chunk in _chunk_text(content, chunk_size=250):
            all_chunks.append(chunk)
            metadata.append(
                {"content": chunk, "source": filename, "paragraph": paragraph_id}
            )
            paragraph_id += 1

    _METADATA = metadata

    if not all_chunks:
        _INDEX = None
        return

    if _MODEL is None:
        _MODEL = SentenceTransformer(_MODEL_NAME)

    embeddings = _MODEL.encode(
        all_chunks,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    ).astype(np.float32)

    dim = int(embeddings.shape[1])
    index = faiss.IndexFlatIP(dim)  # cosine similarity when normalized
    index.add(embeddings)

    _INDEX = index


def retrieve(query: str, top_k: int = 3) -> list[dict[str, str]]:
    """
    Retrieve top_k relevant chunks from the markdown knowledge base.

    Returns:
        [
          {"content": "...", "source": "filename.md"},
          ...
        ]
    """
    _ensure_built()

    if not query or _INDEX is None or _MODEL is None or not _METADATA:
        return []

    q = query.strip()
    if not q:
        return []

    query_emb = _MODEL.encode(
        [q],
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    ).astype(np.float32)

    k = max(1, int(top_k))
    k = min(k, len(_METADATA))

    scores, indices = _INDEX.search(query_emb, k)

    results: list[dict[str, str]] = []
    for idx in indices[0].tolist():
        if idx < 0 or idx >= len(_METADATA):
            continue
        results.append(_METADATA[idx])

    return results


# Build index on first import
_ensure_built()


