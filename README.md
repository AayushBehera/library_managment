# SearchEngine

A multi-language hybrid search engine that ingests real books and research papers from open libraries (archive.org, Project Gutenberg, arXiv) and serves them through keyword, semantic, and fused hybrid search.

Ships with a **bundled 45-document real corpus** (~29 MB of public-domain philosophy, literature, science, history, and economics) so the stack is searchable the moment it boots — no demo data, no API keys required.

## Architecture

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐     ┌──────────────────┐
│   Frontend   │────▶│  Java API Gateway │────▶│  Python AI Pipe  │     │  Rust Search Core │
│  (Next.js)   │     │  (Spring Boot)    │────▶│  (FastAPI)       │     │  (Axum + gRPC)    │
└─────────────┘     └──────────────────┘     └─────────────────┘     └──────────────────┘
                             │                        │                        │
                             └──────── Protobuf contracts (proto/search.proto) ────────┘

Data flow:  archive.org / Gutenberg / arXiv ──▶ ai-pipeline (parse → clean → chunk → embed)
            ai-pipeline ──sync──▶ Java API (Postgres metadata, filters, document views)
```

## Tech Stack

| Service | Language | Framework | Port | Hosting |
|---------|----------|-----------|------|---------|
| Frontend | TypeScript | Next.js 14 + Tailwind | 3000 | Vercel |
| API Gateway | Java 21 | Spring Boot 3.3 | 8080 | Render |
| AI Pipeline | Python 3.11 | FastAPI | 8001 | Render |
| Search Core | Rust | Axum + Tonic | 50051 | Render |
| Database | PostgreSQL 16 | — | 5432 | Managed |
| Cache | Redis 7 | — | 6379 | Managed |

## How It Works

1. **Ingestion** — documents are downloaded from open-library APIs, then parsed (PDF/HTML/TXT/DOCX), cleaned, chunked with overlap, persisted, and embedded with `all-MiniLM-L6-v2`.
2. **Search** — every query runs two legs: BM25 over all indexed chunks and cosine similarity over embeddings; results are fused with Reciprocal Rank Fusion. If the embedding model is unavailable, the BM25 leg still returns ranked results.
3. **Sync** — on startup the pipeline registers its corpus with the Java gateway (`POST /internal/documents/sync`), making documents available in DB-backed keyword search, filters, and detail views.

## Quick Start

```bash
docker compose up --build -d
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 |
| API Gateway | http://localhost:8080/health |
| AI Pipeline | http://localhost:8001/health |

That's it — the bundled dataset loads and syncs automatically.

### Manual Setup

```bash
# Frontend
cd frontend && npm install && npm run dev

# Java API Gateway (Java 21 + Maven)
cd backend-api && mvn spring-boot:run

# Python AI Pipeline
cd ai-pipeline && pip install . && uvicorn src.main:app --port 8001

# Rust Search Core
cd core-engine && cargo run
```

## Loading More Data

Grow the corpus from three keyless public sources:

```bash
make seed-books                                                  # all sources, 10 docs each
cd ai-pipeline && python -m src.sources --source gutenberg \
    --query "detective" --limit 20                               # custom source/query
docker compose --profile seed run --rm seed-books                # inside Docker
make sync-dataset                                                # re-push corpus to backend DB
```

| Source | Content |
|--------|---------|
| `archiveorg` | Full-text scans & books via the Internet Archive |
| `gutenberg` | Project Gutenberg public-domain books |
| `arxiv` | Research papers (PDF full text) |

## API Endpoints (Gateway :8080)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/search` | Hybrid / semantic / keyword search with filters |
| `POST` | `/semantic-search` | Pure vector search |
| `POST` | `/ingest` | Ingest a document (full-text processing) |
| `GET` | `/document/{id}` | Document details |
| `GET` | `/document/{id}/related` | Related documents |
| `GET` | `/document/{id}/summary` | Extractive summary |
| `POST` | `/verify` | Source credibility check |
| `GET` | `/filters` | Available facet values |
| `POST` | `/ai/chat` | AI-assisted answers over the corpus |
| `GET` | `/health` | Health check |

The AI pipeline (:8001) mirrors `/search`, `/ingest`, `/verify`, plus `/sync-dataset`.

## Project Structure

```
├── proto/search.proto           # Canonical protobuf contract (single source of truth)
├── frontend/                    # Next.js UI (app/, components/, hooks/, lib/)
├── backend-api/                 # Spring Boot gateway (REST + gRPC services, Postgres/JPA)
├── ai-pipeline/
│   ├── data/seed-corpus/        # Bundled 45-doc real dataset (~29 MB)
│   └── src/
│       ├── ingest/              # Parser → cleaner → chunker → pipeline
│       ├── embeddings/          # sentence-transformers + persistent vector index
│       ├── ranking/             # BM25, RRF fusion, trust scoring, summarization
│       ├── sources.py           # archive.org / Gutenberg / arXiv fetchers
│       └── main.py              # FastAPI app
├── core-engine/                 # Rust inverted index + query engine
├── docker-compose.yml           # Full stack with healthchecks
└── render.yaml                  # Render blueprint
```

## Configuration

Copy `.env.example` to `.env`:

```bash
DATABASE_URL=postgresql://search:search@localhost:5432/searchdb
REDIS_URL=redis://localhost:6379
AI_PIPELINE_URL=http://localhost:8001
CORE_ENGINE_URL=http://localhost:50051
BACKEND_API_URL=http://localhost:8080
EMBEDDING_MODEL=all-MiniLM-L6-v2
AI_PROVIDER=gemini            # gemini | openrouter | groq
AI_API_KEY=your-api-key-here  # optional — powers /ai/chat only
AI_MODEL=gemini-2.0-flash
SEED_DATASET_PATH=data/seed-corpus   # set elsewhere to skip bundled corpus
```

Everything works without `AI_API_KEY`; only conversational AI features need one.

## Development

```bash
make docker-up      # full stack
make test           # pytest + cargo test + mvn test
make proto-generate # IDE stubs from canonical proto
make seed-books     # grow the corpus
```

## License

MIT
