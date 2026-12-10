import json
import shutil
from pathlib import Path

import numpy as np

from app.config import TOP_K_RESULTS, VECTORSTORE_DIR


def _session_dir(session_id: str) -> Path:
    safe_id = "".join(ch for ch in session_id if ch.isalnum() or ch in {"-", "_"})
    if not safe_id:
        raise ValueError("Invalid session_id.")
    return VECTORSTORE_DIR / safe_id


def save_session_chunks(
    session_id: str,
    url: str,
    title: str,
    chunks: list[str],
    embeddings: list[list[float]],
    append: bool = True,
) -> int:
    """Persist chunks and embeddings for a session, returning total stored chunks."""
    target_dir = _session_dir(session_id)
    target_dir.mkdir(parents=True, exist_ok=True)
    chunks_path = target_dir / "chunks.json"
    vectors_path = target_dir / "embeddings.npy"

    existing_records: list[dict] = []
    existing_vectors: np.ndarray | None = None

    if append and chunks_path.exists() and vectors_path.exists():
        existing_records = json.loads(chunks_path.read_text(encoding="utf-8"))
        existing_vectors = np.load(vectors_path)

    new_records = [
        {"url": url, "title": title, "text": chunk}
        for chunk in chunks
    ]
    new_vectors = np.asarray(embeddings, dtype=np.float32)

    all_records = existing_records + new_records
    all_vectors = (
        np.vstack([existing_vectors, new_vectors])
        if existing_vectors is not None and existing_vectors.size > 0
        else new_vectors
    )

    chunks_path.write_text(json.dumps(all_records, ensure_ascii=False, indent=2), encoding="utf-8")
    np.save(vectors_path, all_vectors)
    return len(all_records)


def search_similar(
    session_id: str,
    query_embedding: list[float],
    top_k: int = TOP_K_RESULTS,
) -> list[dict]:
    """Return the top-k most similar chunks for a session using cosine similarity."""
    target_dir = _session_dir(session_id)
    chunks_path = target_dir / "chunks.json"
    vectors_path = target_dir / "embeddings.npy"

    if not chunks_path.exists() or not vectors_path.exists():
        raise FileNotFoundError("No indexed web pages found for this session.")

    records: list[dict] = json.loads(chunks_path.read_text(encoding="utf-8"))
    vectors = np.load(vectors_path)
    if vectors.size == 0 or not records:
        return []

    query_vec = np.asarray(query_embedding, dtype=np.float32)
    query_norm = np.linalg.norm(query_vec)
    doc_norms = np.linalg.norm(vectors, axis=1)

    denom = np.where(doc_norms * query_norm == 0, 1e-10, doc_norms * query_norm)
    scores = (vectors @ query_vec) / denom

    k = min(top_k, len(records))
    top_indices = np.argsort(scores)[::-1][:k]

    results: list[dict] = []
    for idx in top_indices:
        record = dict(records[int(idx)])
        record["score"] = float(scores[int(idx)])
        results.append(record)
    return results


def clear_session(session_id: str) -> bool:
    """Delete stored vectors and chunks for a session."""
    target_dir = _session_dir(session_id)
    if target_dir.exists():
        shutil.rmtree(target_dir)
        return True
    return False
