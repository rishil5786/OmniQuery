# OmniQuery

A full-stack Retrieval-Augmented Generation (RAG) web application for scraping web pages and chatting with their content using Google's Gemini API, FastAPI, NumPy vector search, and React.

## Features

- **Private by Design**: Your Gemini API key stays in browser memory and is sent per-request without persistent server storage.
- **Multi-URL Session Indexing**: Add one or more web pages to an isolated session and query across all of them.
- **Clean Web Extraction**: Strips scripts, styles, navigation, and boilerplate HTML to extract readable page text.
- **Grounded Answers with Sources**: Returns answers alongside the source page titles, URLs, and cosine similarity scores.
- **Containerized**: Ready to run with Docker and Docker Compose.

## Architecture

- **Frontend**: React 19, TypeScript, Vite, Vanilla CSS (`nginx` in Docker)
- **Backend**: FastAPI, `httpx`, `beautifulsoup4`, `numpy`, `google-genai`
- **Infrastructure**: Docker & Docker Compose

### RAG Workflow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant Store as Session Vector Store
    participant Gemini

    Note over User, Gemini: Web Page Ingestion
    User->>Frontend: Enter URL
    Frontend->>Backend: POST /api/ingest
    Backend->>Backend: Scrape & Clean HTML + Chunk Text
    Backend->>Gemini: Generate Embeddings
    Gemini-->>Backend: Vector Embeddings
    Backend->>Store: Save Chunks & NumPy Vectors
    Backend-->>Frontend: Indexed Summary (200 OK)

    Note over User, Gemini: Retrieval-Augmented Generation
    User->>Frontend: Ask Question
    Frontend->>Backend: POST /api/ask
    Backend->>Gemini: Embed Question
    Gemini-->>Backend: Query Vector
    Backend->>Store: Cosine Similarity Search
    Store-->>Backend: Top-K Context Chunks
    Backend->>Gemini: Context + Question
    Gemini-->>Backend: Grounded Answer
    Backend-->>Frontend: Answer + Sources
    Frontend-->>User: Display Response
```

## Quick Start (Docker)

```bash
git clone https://github.com/rishil5786/OmniQuery.git
cd OmniQuery
docker-compose up --build
```

- **Frontend**: `http://localhost:5173`
- **Backend API**: `http://localhost:8000`
- **Interactive API Docs**: `http://localhost:8000/docs`

## Manual Development Setup

### Backend (Python 3.11+)

```bash
cd backend
python -m venv venv
# Linux/macOS:
source venv/bin/activate
# Windows (PowerShell):
# venv\Scripts\Activate.ps1

pip install -r requirements.txt
uvicorn app.main:app --reload
```

### Frontend (Node.js 18+)

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/api/validate-key` | Validate a Gemini API key |
| `POST` | `/api/ingest` | Scrape, chunk, embed, and index a URL |
| `POST` | `/api/upload` | Parse, chunk, embed, and index a document (`.pdf`, `.docx`, `.txt`, `.md`) |
| `POST` | `/api/ask` | Ask a question against indexed URLs and documents |
| `DELETE` | `/api/clear` | Delete a session's vector store |
| `GET` | `/health` | Backend health check |
