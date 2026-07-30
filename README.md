# Enterprise AI Knowledge Hub

> A production-grade RAG application for enterprise document search and Q&A, powered by Google Gemini 2.5 Flash, LangGraph, FAISS, and FastAPI.

---

## Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                        React Frontend                        │
│   Sidebar | Upload Panel | Chat Window | Source Cards        │
└─────────────────────┬────────────────────────────────────────┘
                      │  REST API (FastAPI)
┌─────────────────────▼────────────────────────────────────────┐
│                     FastAPI Backend                          │
│  /upload  /chat  /documents  /history  /health               │
└──────┬──────────────┬──────────────────────────────────────  ┘
       │              │
  ┌────▼────┐   ┌─────▼──────────────────────────────────────┐
  │  SQLite │   │           LangGraph RAG Pipeline            │
  │  DB     │   │                                             │
  └─────────┘   │  ┌───────────┐   ┌────────────────────┐    │
                │  │ Retriever │──▶│  Context Builder   │    │
                │  └───────────┘   └────────┬───────────┘    │
                │                           │                 │
                │  ┌────────────────────────▼───────────┐    │
                │  │         Reasoning Node             │    │
                │  │    (Gemini 2.5 Flash + History)    │    │
                │  └────────────────────────┬───────────┘    │
                │                           │                 │
                │  ┌────────────────────────▼───────────┐    │
                │  │       Validation Node              │    │
                │  └────────────────────────┬───────────┘    │
                │                           │                 │
                │  ┌────────────────────────▼───────────┐    │
                │  │      Final Response Node           │    │
                │  └────────────────────────────────────┘    │
                └─────────────────────────────────────────────┘
                      │
              ┌───────▼──────────┐
              │  FAISS Vector DB │
              │  (Embeddings +   │
              │   Metadata)      │
              └──────────────────┘
```

---

## Folder Structure

```
enterprise-ai-knowledge-hub/
├── backend/
│   ├── api/routes/         # FastAPI route handlers
│   │   ├── chat.py
│   │   ├── documents.py
│   │   ├── health.py
│   │   ├── history.py
│   │   └── upload.py
│   ├── database/           # SQLAlchemy models + async DB
│   ├── embeddings/         # SentenceTransformer singleton
│   ├── graph/              # LangGraph nodes, state, workflow
│   ├── prompts/            # Prompt templates
│   ├── retriever/          # PDF processing + chunking
│   ├── services/           # Business logic
│   ├── vectorstore/        # FAISS store (persist + search)
│   ├── config.py
│   ├── main.py
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── api/            # Axios API clients
│       ├── components/     # React UI components
│       └── types/          # TypeScript types
├── docker-compose.yml
└── README.md
```

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TypeScript, TailwindCSS, Vite |
| Backend | Python 3.11, FastAPI, Pydantic v2 |
| AI | LangChain, LangGraph, Google Gemini 2.5 Flash |
| Embeddings | SentenceTransformers (all-MiniLM-L6-v2) |
| Vector DB | FAISS (persisted to disk) |
| Database | SQLite (async via SQLAlchemy + aiosqlite) |
| PDF | PyMuPDF (fitz) |
| Container | Docker + Docker Compose |

---

## Features

- **RAG Pipeline** — 5-node LangGraph workflow: Retrieval → Context Builder → Reasoning → Validation → Response
- **Semantic Search** — FAISS inner-product search with cosine similarity
- **Source Citations** — Every answer cites document name, page number, matched chunk, and similarity score
- **Confidence Scoring** — Low / Medium / High based on retrieval similarity
- **Conversation Memory** — Last 3 turns used as context in each query
- **Document Management** — Upload, list, delete; automatic re-indexing on delete
- **Chat History** — SQLite persistence, session-based, exportable
- **Suggested Questions** — Pre-loaded prompts for new sessions
- **Dark Mode** — Full dark theme with TailwindCSS

---

## Installation

### Local Development

**Backend**

```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Edit .env and set GOOGLE_API_KEY=your_key

uvicorn main:app --reload --port 8000
```

**Frontend**

```bash
cd frontend
npm install
npm run dev
# Open http://localhost:5173
```

### Docker

```bash
cp backend/.env.example backend/.env
# Edit backend/.env with your GOOGLE_API_KEY

docker-compose up --build
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
```

---

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Health check |
| POST | `/api/upload` | Upload and index a PDF |
| POST | `/api/chat` | Query the RAG pipeline |
| GET | `/api/documents` | List all documents |
| DELETE | `/api/document/{id}` | Delete a document |
| GET | `/api/history?session_id=` | Get chat history |
| GET | `/api/sessions` | List all sessions |

---

## Screenshots

> Add screenshots here after running the application.

| Dashboard | Upload | Chat with Sources |
|-----------|--------|-------------------|
| ![Dashboard](screenshots/dashboard.png) | ![Upload](screenshots/upload.png) | ![Chat](screenshots/chat.png) |

---

## Future Improvements

- [ ] OAuth2 / JWT authentication
- [ ] Multi-tenant document namespacing
- [ ] Streaming responses via SSE
- [ ] Re-ranking with cross-encoder models
- [ ] Support for DOCX, PPTX formats
- [ ] Admin analytics dashboard
- [ ] Role-based access control (RBAC)
- [ ] Redis for session cache and rate limiting

---

## Resume Bullets

**Senior AI Engineer — Enterprise AI Knowledge Hub**

- Architected a production-grade RAG system using LangGraph 5-node pipeline (Retrieval → Context Builder → Reasoning → Validation → Response) with Google Gemini 2.5 Flash, achieving grounded answers with confidence scoring and multi-source citations across enterprise PDF corpora.

- Built a full-stack AI platform (FastAPI + React/TypeScript) with FAISS semantic search, SentenceTransformers embeddings, async SQLite persistence, and Dockerized deployment; reduced document search time from hours to seconds for enterprise knowledge retrieval use cases.
