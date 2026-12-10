from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.utils.gemini_client import embed_texts, generate_answer
from app.utils.vector_store import search_similar

router = APIRouter()


class AskRequest(BaseModel):
    session_id: str
    question: str
    api_key: str


@router.post("/ask")
async def ask_question(payload: AskRequest) -> dict:
    """Answer a question using retrieved web page chunks for the session."""
    api_key = payload.api_key.strip()
    question = payload.question.strip()
    if not api_key or not question:
        raise HTTPException(status_code=400, detail="API key and question are required.")

    try:
        query_embedding = embed_texts(api_key, [question])[0]
        contexts = search_similar(payload.session_id, query_embedding)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Retrieval failed: {exc}") from exc

    if not contexts:
        raise HTTPException(status_code=404, detail="No relevant context found.")

    try:
        answer = generate_answer(api_key, question, contexts)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Generation failed: {exc}") from exc

    sources = [
        {
            "title": c["title"],
            "url": c["url"],
            "snippet": c["text"][:220] + ("..." if len(c["text"]) > 220 else ""),
            "score": round(c["score"], 4),
        }
        for c in contexts
    ]

    return {"answer": answer, "sources": sources}
