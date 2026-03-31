# AI Video Search

AI Video Search is a multimodal video retrieval project focused on Vietnamese media archives. The repository combines a FastAPI backend, a Vite/React frontend, FAISS-based retrieval, BLIP captioning, optional OpenAI-powered query expansion and RAG, plus a collection of scripts for indexing and frame-level search.

## What This Repository Contains

- A FastAPI backend for frame retrieval, RAG answering, and CSV export
- A React frontend for search, preview, and demo workflows
- Shared schemas and text utilities for Vietnamese-aware processing
- Retrieval scripts for building embeddings and running FAISS search
- Docker files for running the frontend and backend together

## Current Runtime Shape

The current frontend entry point is [`frontend/src/main.tsx`](/Users/kunne/Kunne/Project/Video Search AI Agent/frontend/src/main.tsx), which mounts [`SimpleApp.tsx`](/Users/kunne/Kunne/Project/Video Search AI Agent/frontend/src/SimpleApp.tsx).

That means the most direct working UI flow today is:

- Frame retrieval via `POST /api/v1/search/frames-cli`
- RAG answering via `POST /api/v1/search/rag/generate`
- CSV export via `POST /api/v1/search/frames-cli/export-csv`

The richer routed UI under [`frontend/src/App.tsx`](/Users/kunne/Kunne/Project/Video Search AI Agent/frontend/src/App.tsx) is still present in the codebase, but it is not the default app entry at the moment.

## Repository Structure

```text
Video Search AI Agent/
├── backend/          # FastAPI app, retrieval scripts, models, services, tests
├── frontend/         # Vite + React frontend
├── shared/           # Shared schemas, constants, and utilities
├── docker/           # Dockerfiles and docker-compose
├── frontend_guide.md # Minimal local frontend/backend startup notes
└── README.md
```

## Key Files

### Backend

- [`backend/app/main.py`](/Users/kunne/Kunne/Project/Video Search AI Agent/backend/app/main.py): FastAPI entry point and router registration
- [`backend/app/api/search.py`](/Users/kunne/Kunne/Project/Video Search AI Agent/backend/app/api/search.py): Active retrieval, RAG, and CSV export endpoints
- [`backend/app/services/llm_service.py`](/Users/kunne/Kunne/Project/Video Search AI Agent/backend/app/services/llm_service.py): Query parsing, OCR correction, and answer generation with optional OpenAI usage
- [`backend/app/services/rag_service.py`](/Users/kunne/Kunne/Project/Video Search AI Agent/backend/app/services/rag_service.py): Frame captioning, metadata loading, context building, and RAG orchestration
- [`backend/app/services/blip_service.py`](/Users/kunne/Kunne/Project/Video Search AI Agent/backend/app/services/blip_service.py): BLIP-based image caption generation
- [`backend/app/services/scene_segmentation.py`](/Users/kunne/Kunne/Project/Video Search AI Agent/backend/app/services/scene_segmentation.py): Scene segmentation and frame extraction helpers
- [`backend/app/db/vector_db.py`](/Users/kunne/Kunne/Project/Video Search AI Agent/backend/app/db/vector_db.py): FAISS/vector index access
- [`backend/scripts/search_text_frame.py`](/Users/kunne/Kunne/Project/Video Search AI Agent/backend/scripts/search_text_frame.py): CLI search utility for frame retrieval
- [`backend/embedding_model_2.py`](/Users/kunne/Kunne/Project/Video Search AI Agent/backend/embedding_model_2.py): Embedding generation workflow

### Frontend

- [`frontend/src/SimpleApp.tsx`](/Users/kunne/Kunne/Project/Video Search AI Agent/frontend/src/SimpleApp.tsx): Current mounted demo UI
- [`frontend/src/pages/Home.tsx`](/Users/kunne/Kunne/Project/Video Search AI Agent/frontend/src/pages/Home.tsx): Richer landing page UI
- [`frontend/src/pages/SearchResults.tsx`](/Users/kunne/Kunne/Project/Video Search AI Agent/frontend/src/pages/SearchResults.tsx): Search results page
- [`frontend/src/components/SearchBar.tsx`](/Users/kunne/Kunne/Project/Video Search AI Agent/frontend/src/components/SearchBar.tsx): Shared search input for text, image, and audio modes
- [`frontend/src/components/VideoPlayer.tsx`](/Users/kunne/Kunne/Project/Video Search AI Agent/frontend/src/components/VideoPlayer.tsx): Scene preview modal and playback controls
- [`frontend/src/api/searchApi.ts`](/Users/kunne/Kunne/Project/Video Search AI Agent/frontend/src/api/searchApi.ts): API client functions

### Shared

- [`shared/schemas/search_request.py`](/Users/kunne/Kunne/Project/Video Search AI Agent/shared/schemas/search_request.py): Search request schema
- [`shared/schemas/search_response.py`](/Users/kunne/Kunne/Project/Video Search AI Agent/shared/schemas/search_response.py): Search response schema
- [`shared/utils/timecode.py`](/Users/kunne/Kunne/Project/Video Search AI Agent/shared/utils/timecode.py): Timecode helpers
- [`shared/utils/vn_text.py`](/Users/kunne/Kunne/Project/Video Search AI Agent/shared/utils/vn_text.py): Shared Vietnamese text utility placeholder

## High-Level Pipeline

### Offline / Indexing

1. Extract or segment scenes from source video
2. Generate frame-level visual features
3. Collect OCR and ASR metadata
4. Build embeddings
5. Store searchable metadata and FAISS indexes

### Online / Retrieval

1. Accept a text query
2. Optionally expand/normalize the query with the LLM service
3. Search the FAISS index
4. Enrich top results with frame metadata
5. Optionally generate a RAG answer for a selected frame
6. Optionally export results as CSV

## Backend Setup

### Requirements

- Python 3.10+
- `pip`
- Local model/data directories under `backend/data` or repo-level `data`, depending on your workflow

Install Python dependencies:

```bash
cd backend
pip install -r requirements.txt
```

Start the API server:

```bash
cd backend
uvicorn app.main:app --reload
```

Default backend URL:

```text
http://localhost:8000
```

## Frontend Setup

### Requirements

- Node.js 18+
- `npm`

Install and run:

```bash
cd frontend
npm install
npm run dev
```

Default frontend URL:

```text
http://localhost:3000
```

## Docker

Run both services with Docker Compose:

```bash
cd docker
docker compose up --build
```

## Retrieval Scripts

The repository also includes CLI-oriented retrieval helpers.

### Build embeddings

```bash
cd backend
python embedding_model_2.py
```

### Build FAISS indexes

```bash
cd backend
python -c "from app.db.vector_db import build_and_save_indexes_v2; build_and_save_indexes_v2('data/embeddings_v2','data/faiss_index_v2')"
```

### Run text-to-frame retrieval

```bash
cd backend
python scripts/search_text_frame.py "warning sign about landslide risk shown on HTV9 HD at 06:31:31 with a ticker at the bottom" --use-llm --embeddings-root data/embeddings_v2 --index-dir data/faiss_index_v2
```

## Notes About Language-Specific Data

This codebase is now documented in English, but some Vietnamese strings intentionally remain in the source where they are part of the retrieval logic itself, for example:

- Vietnamese query examples used for testing
- OCR correction dictionaries
- Vietnamese normalization stopword lists
- Object/entity labels required for Vietnamese search behavior

Those data values are part of the model and retrieval behavior, not leftover UI/documentation text.
