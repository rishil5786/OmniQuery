# OmniQuery

**Chat with any website or document in one unified, privacy-first RAG workspace.**

OmniQuery is a full-stack Retrieval-Augmented Generation (RAG) application built with **FastAPI**, **React + TypeScript**, **NumPy vector search**, and **Google's Gemini API**. Add web page URLs, upload documents (`.pdf`, `.docx`, `.txt`, `.md`), or mix both in the same session to get grounded answers with source citations.

![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React_19-61DAFB?style=flat&logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=flat&logo=typescript&logoColor=white)
![Gemini](https://img.shields.io/badge/Google_Gemini-4285F4?style=flat&logo=google&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)

---

## Key Results & Resume Highlights

- **6-Endpoint FastAPI RAG Backend + React 19 TypeScript SPA**: Built end-to-end ingestion, session-isolated vector storage, and grounded Q&A across `POST /api/validate-key`, `POST /api/ingest`, `POST /api/upload`, `POST /api/ask`, `DELETE /api/clear`, and `GET /health`.
- **Unified Multi-Source Ingestion**: Combines live HTML web scraping (`httpx` + `BeautifulSoup`, stripping boilerplate tags) and **4 document formats** (`.pdf`, `.docx`, `.txt`, `.md`) into a single queryable session store.
- **Tuned Retrieval & Grounded Citations**: Uses `gemini-embedding-001` (batched at **50 texts/call**), `1,000`-character overlapping chunks (`200`-char overlap), **NumPy `float32` cosine similarity** (`Top-4` retrieval), and `gemini-2.5-flash` generation returning source URLs/filenames, `220`-char snippets, and **4-decimal** similarity scores.
- **Containerized Deployment**: Packaged with **Docker Compose** (FastAPI on port `8000`, Nginx-served React frontend on port `5173`) with browser-memory-only API key handling.

---

## Features

- **Unified Multi-Source RAG**: Index live web pages (`http://` / `https://`) and local documents (`.pdf`, `.docx`, `.txt`, `.md`) into the same session and query across all of them.
- **Private by Design**: Your Gemini API key stays in browser memory only and is never persisted to disk on the server.
- **Session Isolation**: Each session maintains its own isolated vector store (`chunks.json` + `embeddings.npy`) that can be reset anytime.
- **Grounded Answers with Citations**: Every response includes the matching source titles, URLs/document names, and cosine similarity scores.
- **Clean Extraction & Chunking**: Strips scripts, styles, and navigation boilerplate from HTML pages and splits text into overlapping word-boundary chunks.
- **One-Command Docker Setup**: Production-ready Dockerfiles for both backend and frontend (`nginx` reverse proxy).

---

## Architecture

### System Diagram

```mermaid
graph TD
    User([User])
    subgraph "Frontend (React + TypeScript + Vite)"
        UI[Browser UI]
        Mem[In-Memory API Key & Session State]
    end
    subgraph "Backend (FastAPI)"
        API[REST API /api/*]
        subgraph "Ingestion Pipeline"
            Scraper[Web Scraper - httpx + BeautifulSoup]
            Parser[Doc Parser - PDF / DOCX / TXT / MD]
            Chunker[Text Chunker]
        end
        subgraph "Session Vector Store"
            Vec[(NumPy Embeddings .npy)]
            Meta[(Chunks Metadata .json)]
        end
        Gemini[Google Gemini API]
    end

    User <--> UI
    UI <--> Mem
    Mem <--> API
    API --> Scraper
    API --> Parser
    Scraper --> Chunker
    Parser --> Chunker
    Chunker --> Gemini
    Gemini --> Vec
    Gemini --> Meta
    API --> Vec
    Vec --> Meta
    Meta --> Gemini
    Gemini --> API
```

### RAG Workflow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant Backend
    participant Store as Session Vector Store
    participant Gemini

    Note over User, Gemini: 1. Source Ingestion (URL or Document)
    User->>Frontend: Add URL or Upload File (.pdf, .docx, .txt, .md)
    Frontend->>Backend: POST /api/ingest or POST /api/upload
    Backend->>Backend: Extract Text & Split into Overlapping Chunks
    Backend->>Gemini: Embed Chunks (gemini-embedding-001)
    Gemini-->>Backend: Vector Embeddings
    Backend->>Store: Save Chunks & NumPy Vectors
    Backend-->>Frontend: Indexed Summary (200 OK)

    Note over User, Gemini: 2. Retrieval-Augmented Generation
    User->>Frontend: Ask Question
    Frontend->>Backend: POST /api/ask
    Backend->>Gemini: Embed Question
    Gemini-->>Backend: Query Vector
    Backend->>Store: Cosine Similarity Search (Top-K)
    Store-->>Backend: Relevant Context Chunks
    Backend->>Gemini: Context + Question (gemini-2.5-flash)
    Gemini-->>Backend: Grounded Answer
    Backend-->>Frontend: Answer + Source Citations
    Frontend-->>User: Display Response
```

---

## Getting Started

### Prerequisites

- **Docker & Docker Compose** *(for containerized run)*, **or**
- **Python 3.11+** and **Node.js 18+** *(for local development)*
- A **Google Gemini API Key**

### Option 1: Quick Start with Docker

```bash
git clone https://github.com/rishil5786/OmniQuery.git
cd OmniQuery
docker-compose up --build
```

- **App UI**: `http://localhost:5173`
- **Backend API**: `http://localhost:8000`
- **Swagger API Docs**: `http://localhost:8000/docs`

### Option 2: Manual Development Setup

#### 1. Start the Backend

```bash
cd backend
python -m venv venv
# Linux / macOS:
source venv/bin/activate
# Windows (PowerShell):
# venv\Scripts\Activate.ps1

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

#### 2. Start the Frontend

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser. Vite automatically proxies `/api/*` requests to `http://localhost:8000`.

---

## API Reference

| Method | Endpoint | Input | Description |
| --- | --- | --- | --- |
| `POST` | `/api/validate-key` | JSON `{ api_key }` | Verify a Gemini API key |
| `POST` | `/api/ingest` | JSON `{ url, api_key, session_id? }` | Scrape, chunk, embed, and index a web page |
| `POST` | `/api/upload` | Multipart `file`, `api_key`, `session_id?` | Parse, chunk, embed, and index a document |
| `POST` | `/api/ask` | JSON `{ session_id, question, api_key }` | Retrieve top-K chunks and generate an answer |
| `DELETE` | `/api/clear` | Query `?session_id=...` | Delete all indexed data for a session |
| `GET` | `/health` | — | Health check endpoint |

### Configuration & Operational Notes

- **Default RAG Parameters** (`backend/app/config.py`): `CHUNK_SIZE = 1000` characters, `CHUNK_OVERLAP = 200` characters, `TOP_K_RESULTS = 4`, `REQUEST_TIMEOUT_SECONDS = 15.0`, embedding batch size = `50`.
- **Session Persistence**: Vector stores (`backend/app/vectorstore/<session_id>/`) persist on disk until `DELETE /api/clear` is called.
- **Testing Status**: No automated test suite or CI workflow is currently included.

---

## Project Structure

```text
OmniQuery/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── validate.py      # Gemini API key validation
│   │   │   ├── ingest.py        # Web URL ingestion endpoint
│   │   │   ├── upload.py        # Document upload endpoint
│   │   │   ├── ask.py           # RAG retrieval + generation endpoint
│   │   │   └── clear.py         # Session reset endpoint
│   │   ├── utils/
│   │   │   ├── scraper.py       # httpx + BeautifulSoup HTML extractor
│   │   │   ├── doc_parser.py    # PDF, DOCX, TXT, MD text extractor
│   │   │   ├── chunker.py       # Overlapping text chunker
│   │   │   ├── gemini_client.py # Gemini embedding & generation wrapper
│   │   │   └── vector_store.py  # Session-isolated NumPy cosine store
│   │   ├── config.py            # Model names, chunk sizes, timeouts
│   │   └── main.py              # FastAPI app & CORS configuration
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── services/api.ts      # Typed backend API client
│   │   ├── types/index.ts       # TypeScript interfaces
│   │   ├── App.tsx              # Main UI (API key, sources, chat)
│   │   └── App.css              # Dark glassmorphism styles
│   ├── Dockerfile
│   ├── nginx.conf               # Reverse proxy for /api/ in Docker
│   └── package.json
├── docker-compose.yml
└── README.md
```
