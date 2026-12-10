from google import genai

from app.config import EMBEDDING_MODEL, GENERATION_MODEL


def validate_api_key(api_key: str) -> bool:
    """Verify a Gemini API key by listing available models."""
    client = genai.Client(api_key=api_key)
    models = client.models.list(config={"page_size": 1})
    return any(True for _ in models)


def embed_texts(api_key: str, texts: list[str]) -> list[list[float]]:
    """Generate vector embeddings for a list of text strings."""
    if not texts:
        return []

    client = genai.Client(api_key=api_key)
    embeddings: list[list[float]] = []

    # Batch in groups of 50 to stay well within request payload limits.
    batch_size = 50
    for idx in range(0, len(texts), batch_size):
        batch = texts[idx : idx + batch_size]
        response = client.models.embed_content(
            model=EMBEDDING_MODEL,
            contents=batch,
        )
        for item in response.embeddings:
            embeddings.append(list(item.values))

    return embeddings


def generate_answer(api_key: str, question: str, contexts: list[dict]) -> str:
    """Generate a grounded answer from retrieved web page chunks."""
    client = genai.Client(api_key=api_key)
    formatted_context = "\n\n---\n\n".join(
        f"Source: {c['title']} ({c['url']})\n{c['text']}" for c in contexts
    )

    prompt = (
        "You are OmniQuery, a helpful assistant that answers questions strictly using "
        "the provided web page context. If the answer is not in the context, say so clearly.\n\n"
        f"Context:\n{formatted_context}\n\n"
        f"Question: {question}\n\n"
        "Answer clearly and concisely:"
    )

    response = client.models.generate_content(
        model=GENERATION_MODEL,
        contents=prompt,
    )
    return (response.text or "").strip()
