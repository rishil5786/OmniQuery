import uuid

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.utils.chunker import chunk_text
from app.utils.doc_parser import extract_text_from_file
from app.utils.gemini_client import embed_texts
from app.utils.vector_store import save_session_chunks

router = APIRouter()


@router.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    api_key: str = Form(...),
    session_id: str | None = Form(None),
) -> dict:
    """Parse an uploaded document (PDF/DOCX/TXT/MD), chunk, embed, and store it."""
    cleaned_key = api_key.strip()
    if not cleaned_key:
        raise HTTPException(status_code=400, detail="Gemini API key is required.")

    filename = file.filename or "document"
    active_session = session_id.strip() if session_id else str(uuid.uuid4())
    raw_bytes = await file.read()

    try:
        text = extract_text_from_file(filename, raw_bytes)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    chunks = chunk_text(text)
    if not chunks:
        raise HTTPException(status_code=400, detail="Could not extract usable text chunks.")

    try:
        embeddings = embed_texts(cleaned_key, chunks)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Embedding failed: {exc}") from exc

    source_ref = f"doc://{filename}"
    total_chunks = save_session_chunks(
        session_id=active_session,
        url=source_ref,
        title=filename,
        chunks=chunks,
        embeddings=embeddings,
        append=True,
    )

    return {
        "session_id": active_session,
        "url": source_ref,
        "title": filename,
        "chunks_added": len(chunks),
        "total_chunks": total_chunks,
    }
