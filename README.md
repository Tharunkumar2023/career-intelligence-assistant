# Career Intelligence Assistant

Career Intelligence Assistant is a fullstack proof-of-concept built to analyze resumes against job descriptions, compute match scores, discover skill gaps, and support conversational questions about fit.

This repo implements Option 4 from the assignment: a **Career Intelligence Assistant**.

---

## Hardware constraints used for development

- Windows 10
- 4 GB RAM available for the VM/workspace
- AMD Pro CPU
- Local development only; no GPU available
- Low-resource decision-making influenced the architecture and model choices

> These constraints drove the choice of a lightweight embedding model, local Chroma persistence, and a simple demo-ready architecture.

---

## What’s included

- `backend/` — FastAPI backend for upload, chunking, embedding, analysis, retrieval, chat, and reset
- `frontend/` — React + Vite UI for resume/job upload, match visualization, conversational chat, and workspace reset
- `docker-compose.yml` — optional Docker compose setup for running backend and frontend together
- `backend/data/` — local storage for uploads, chunks, and Chroma persistence
- `backend/tests/` — unit tests covering parsing, chunking, embeddings, retrieval, scoring, and security

---

## Quick setup

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate   # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Optional (Docker Compose)

```bash
docker-compose up --build
```

Then open the frontend at `http://localhost:5173`.

---

## Architecture overview

1. Upload resume and job description files from the browser
2. Backend extracts text from PDF / TXT files
3. Text is chunked and saved under `backend/data/chunks`
4. Chunks are embedded using `sentence-transformers` and persisted to Chroma
5. `analysis/match` computes resume-job similarity and skill gaps
6. `chat` uses retrieved chunks and match data to answer conversational questions

### Key components

- `backend/api/upload.py` — file upload, parsing, chunking, and resume auto-indexing
- `backend/api/chunks.py` — explicit chunk processing endpoint
- `backend/api/embeddings.py` — vectorizing chunks and creating Chroma collections
- `backend/api/analysis.py` — match scoring and skill comparison
- `backend/api/chat.py` — chat endpoint with question intent handling and RAG-style response generation
- `backend/services/generator.py` — lightweight answer generator
- `backend/services/retriever.py` — Chroma search wrapper
- `frontend/src/App.tsx` — UI flow and chat state management

---

## RAG / LLM approach and decisions

### Final choice
- Embedding model: `all-MiniLM-L6-v2`
- Vector database: Chroma local persistence
- Retrieval: top-k search over resume and job chunk collections
- Chat generation: application-specific generator stub using retrieved content + match metadata

### Why these choices
- `all-MiniLM-L6-v2` is CPU-friendly and workable within 4GB RAM constraints
- Chroma is easy to run locally on Windows and supports persistence without heavy infrastructure
- The generator is intentionally simple so the demo can focus on retrieval, matching, and conversational intent

### Prompt and context management
- Retrieved chunks are merged and deduplicated before generation
- Intent-specific handling is implemented for questions like:
  - “What skills am I missing?”
  - “How does my resume match this job?”
- For out-of-scope questions, the system now explicitly replies that it only supports resume/job fit queries

---

## Key technical decisions

- Chose FastAPI for a lightweight Python backend with quick API routing
- Used React + Vite for a responsive frontend and fast local development
- Stored uploads, chunks, and vector persistence locally in `backend/data`
- Added a reset endpoint/UI button to clear test data cleanly
- Prioritized a clear flow over feature breadth: upload → chunk → embed → match → chat

---

## Engineering standards followed

- Keep features small and testable
- Favor explicit error handling in backend endpoints
- Keep frontend state management simple and predictable
- Log important events for observability (`loguru` for backend events)
- Store test cases in `backend/tests`

### Standards intentionally skipped for MVP

- Full production authentication and authorization
- Real LLM API integration
- Advanced rate limiting and multi-tenant support
- Cloud-native deployment automation

---

## What was built

- Resume upload and job upload support for PDF / TXT files
- Chunking and embedding pipeline with local persistence
- Resume-job match scoring and skills gap calculation
- Conversational chat interface with domain-aware responses
- Workspace reset / cleanup endpoint
- Basic developer documentation and runnable demo setup

---

## How AI tools were used

- Used AI-assisted coding to speed implementation and refactor existing flows
- Validated generated code quickly with tests and manual runs
- Maintained ownership by reviewing all AI suggestions and adjusting logic, especially around chat intent handling and error handling

---

## What would be required for production

- Add authentication, authorization, and secure file storage
- Migrate to managed vector store or cloud-hosted database
- Use a managed LLM service or hosted model with proper prompt templates
- Add async background workers for embeddings/indexing workloads
- Add monitoring, alerting, and usage analytics
- Add rate limits, input validation, and PII handling policies

---

## What I’d do differently with more time

- Replace the generator stub with a real LLM prompt pipeline
- Add better prompt engineering and response ranking
- Add richer UI for job comparison and interview prep
- Add a code/document ingestion option beyond resume/job matching
- Add end-to-end CI and deploy to a cloud provider

---

## Notes

This README is written to describe the current repo, the assignment choice, and the trade-offs made under low-resource hardware constraints.
