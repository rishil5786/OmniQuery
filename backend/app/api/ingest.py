import uuid

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.utils.chunker import chunk_text
from app.utils.gemini_client import embed_texts
from app.utils.scraper import scrape_url
from app.utils.vector_store import save_session_chunks

router = APIRouter()


class IngestRequest(BaseModel):
    url: str
    api_key: str
    session_id: str | None = None


@router.post("/ingest")
async def ingest_url(payload: IngestRequest) -> dict:
    """Scrape a web page, chunk its text, embed it, and store it for the session."""
    api_key = payload.api_key.strip()
    if not api_key:
        raise HTTPException(status_code=400, detail="Gemini API key is required.")

    session_id = payload.session_id.strip() if payload.session_id else str(uuid.uuid4())

    try:
        page = await scrape_url(payload.url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Failed to fetch URL: {exc}") from exc

    chunks = chunk_text(page.text)
    if not chunks:
        raise HTTPException(status_code=400, detail="Could not extract usable text chunks.")

    try:
        embeddings = embed_texts(api_key, chunks)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Embedding failed: {exc}") from exc

    total_chunks = save_session_chunks(
        session_id=session_id,
        url=page.url,
        title=page.title,
        chunks=chunks,
        embeddings=embeddings,
        append=True,
    )

    return {
        "session_id": session_id,
        "url": page.url,
        "title": page.title,
        "chunks_added": len(chunks),
        "total_chunks": total_chunks,
    }
