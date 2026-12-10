from dataclasses import dataclass
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

from app.config import REQUEST_TIMEOUT_SECONDS


@dataclass
class ScrapedPage:
    """Cleaned text and metadata extracted from a web page."""

    url: str
    title: str
    text: str


def validate_url(url: str) -> str:
    """Validate and normalize an HTTP/HTTPS URL."""
    cleaned = url.strip()
    parsed = urlparse(cleaned)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Please provide a valid http:// or https:// URL.")
    return cleaned


async def scrape_url(url: str) -> ScrapedPage:
    """Fetch a web page and extract readable text content."""
    normalized_url = validate_url(url)
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (compatible; OmniQueryBot/1.0; +https://github.com/rishil5786/OmniQuery)"
        )
    }

    async with httpx.AsyncClient(
        follow_redirects=True,
        timeout=REQUEST_TIMEOUT_SECONDS,
        headers=headers,
    ) as client:
        response = await client.get(normalized_url)
        response.raise_for_status()

    content_type = response.headers.get("content-type", "")
    if "html" not in content_type and "text" not in content_type:
        raise ValueError(f"Unsupported content type: {content_type or 'unknown'}")

    soup = BeautifulSoup(response.text, "html.parser")
    for tag in soup(["script", "style", "noscript", "svg", "iframe", "header", "footer", "nav"]):
        tag.decompose()

    title = (soup.title.string.strip() if soup.title and soup.title.string else "") or normalized_url
    lines = [line.strip() for line in soup.get_text(separator="\n").splitlines()]
    text = "\n".join(line for line in lines if line)

    if not text:
        raise ValueError("No readable text content found at the provided URL.")

    return ScrapedPage(url=str(response.url), title=title, text=text)
