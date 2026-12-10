from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.utils.gemini_client import validate_api_key

router = APIRouter()


class ValidateKeyRequest(BaseModel):
    api_key: str


@router.post("/validate-key")
async def validate_key(payload: ValidateKeyRequest) -> dict:
    """Validate that the supplied Gemini API key works."""
    if not payload.api_key.strip():
        raise HTTPException(status_code=400, detail="API key is required.")

    try:
        valid = validate_api_key(payload.api_key.strip())
    except Exception as exc:
        raise HTTPException(status_code=401, detail=f"Invalid Gemini API key: {exc}") from exc

    if not valid:
        raise HTTPException(status_code=401, detail="Invalid Gemini API key.")

    return {"valid": True}
