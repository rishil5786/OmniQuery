from fastapi import APIRouter, HTTPException, Query

from app.utils.vector_store import clear_session

router = APIRouter()


@router.delete("/clear")
async def clear(session_id: str = Query(..., min_length=1)) -> dict:
    """Delete all indexed web pages for a session."""
    try:
        removed = clear_session(session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {"cleared": removed, "session_id": session_id}
