# SearchEngine — AI-Powered Document Discovery Platform

A production-grade, multi-language hybrid search engine combining traditional search logic with AI intelligence for researchers, engineers, analysts, and knowledge workers.

**[Setup Guide](SETUP.md)** | **[Usage Manual](USAGE.md)**

## Architecture

```
┌─────────────┐     ┌──────────────────┐     ┌─────────────────┐     ┌──────────────────┐
│   Frontend   │────▶│  Java API Gateway │────▶│  Python AI Pipe  │     │  Rust Search Core │
│  (Next.js)   │     │  (Spring Boot)    │────▶│  (FastAPI)       │     │  (Axum + BM25)    │
│  Vercel      │     │  Render/Railway   │     │  Render/Railway  │     │  Render/Railway   │
└─────────────┘     └──────────────────┘     └─────────────────┘     └──────────────────┘
                             │                        │                        │
                             └────────── Protobuf / gRPC contracts ────────────┘
```

## Tech Stack

| Service | Language | Framework | Port | Deployment |
|---------|----------|-----------|------|------------|
| Frontend | TypeScript | Next.js 14 + Tailwind | 3000 | Vercel |
| API Gateway | Java 21 | Spring Boot 3.3 | 8080 | Render/Railway |
| AI Pipeline | Python 3.11 | FastAPI | 8001 | Render/Railway |
| Search Core | Rust | Axum | 50051 | Render/Railway |
| Database | PostgreSQL | — | 5432 | Managed |
| Cache | Redis | — | 6379 | Managed |

## Features

### Search Capabilities
- **Keyword search** — BM25-based full-text retrieval via inverted index
- **Semantic search** — Vector similarity with sentence-transformers embeddings
- **Hybrid search** — Reciprocal Rank Fusion combining keyword + semantic results
- **Query expansion** — Automatic synonym and context expansion
- **Faceted filtering** — Domain, type, language, year, trust score

### Document Intelligence
- **Multi-format parsing** — PDF, HTML, DOCX, Markdown, source code
- **Text extraction** — PyMuPDF, BeautifulSoup, python-docx
- **Semantic chunking** — Sentence-aware splitting with overlap
- **Embedding generation** — all-MiniLM-L6-v2 sentence-transformers
- **Auto-classification** — Domain and type detection

### Trust & Verification
- **Source credibility scoring** — Based on known trusted sources
- **Citation awareness** — Reference tracking and validation
- **Duplicate detection** — Near-duplicate identification
- **Verification flags** — Automated quality indicators

### AI Features
- **Relevance explanation** — Why each result matched
- **Extractive summarization** — Key sentence selection
- **Key point extraction** — Important findings identification
- **Confidence scoring** — Multi-factor confidence calculation
- **Related document discovery** — Embedding-based similarity

## Quick Start

### Docker (Recommended)

```bash
docker compose up --build
```

Frontend: http://localhost:3000
API Gateway: http://localhost:8080
AI Pipeline: http://localhost:8001
Search Core: http://localhost:50051

### Feed Open-Corpus Data (archive.org / Project Gutenberg / arXiv)

Pull public-domain books and research papers into the pipeline:

```bash
# Via Makefile (requires ai-pipeline deps installed)
make seed-books

# Or with custom query/limit
cd ai-pipeline && python -m src.sources --source gutenberg --query "fiction" --limit 20

# Or one-shot inside Docker
docker compose --profile seed run --rm seed-books
```

Sources: **archive.org** full-texts, **Project Gutenberg** books, **arXiv** papers — all keyless public APIs.

### Bundled Dataset

`ai-pipeline/data/seed-corpus/` ships 45 real public-domain documents (~29 MB: philosophy, literature, science, history, economics and more, sourced live from Project Gutenberg via archive.org). The pipeline auto-loads it on startup, so search works immediately with zero setup or network access. Delete the folder or point `SEED_DATASET_PATH` elsewhere to skip it.

On startup the pipeline also registers all dataset documents with the backend API (`BACKEND_API_URL`), so they appear in DB-backed keyword search, filters and document detail views. Re-sync manually with `make sync-dataset`.

### Manual Setup

```bash
# Frontend
cd frontend && npm install && npm run dev

# Java API Gateway
cd backend-api && mvn spring-boot:run

# Python AI Pipeline
cd ai-pipeline && pip install . && uvicorn src.main:app --port 8001

# Rust Search Core
cd core-engine && cargo run
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/search` | Hybrid search with filters |
| `POST` | `/semantic-search` | Pure semantic search |
| `POST` | `/ingest` | Ingest a document |
| `GET` | `/document/{id}` | Get document details |
| `GET` | `/document/{id}/related` | Find related documents |
| `GET` | `/document/{id}/summary` | Generate AI summary |
| `POST` | `/verify` | Verify document credibility |
| `GET` | `/filters` | Get available filter options |
| `GET` | `/health` | Health check |

## Project Structure

```
search-engine/
├── proto/                      # Canonical protobuf contract (single source of truth)
│   └── search.proto
├── frontend/                   # Next.js (Vercel)
│   └── src/
│       ├── app/                # Pages & layouts
│       ├── components/         # React components
│       ├── hooks/              # State management
│       ├── lib/                # API client & utils
│       └── types/              # TypeScript types
├── backend-api/                # Java Spring Boot (Render)
│   └── src/main/java/
│       ├── config/             # gRPC, Redis, Security
│       ├── controller/         # REST endpoints
│       ├── model/              # Data models
│       └── service/            # Business logic
├── ai-pipeline/                # Python FastAPI (Render)
│   └── src/
│       ├── ingest/             # Parsing, cleaning, chunking, ingestion
│       ├── embeddings/         # Embedding generation & index
│       ├── ranking/            # Scoring, trust, summarization
│       └── utils/              # Config
├── core-engine/                # Rust (Render)
│   └── src/
│       ├── index/              # Inverted index
│       ├── query/              # Query parsing
│       ├── storage/            # Document storage
│       └── vector/             # Vector similarity
├── docker-compose.yml          # Local / self-hosted deployment
└── render.yaml                 # Render blueprint
```

## Configuration

Copy `.env.example` to `.env` — all services read environment variables:

```bash
DATABASE_URL=postgresql://search:search@localhost:5432/searchdb
REDIS_URL=redis://localhost:6379
AI_PIPELINE_URL=http://localhost:8001
CORE_ENGINE_URL=http://localhost:50051
EMBEDDING_MODEL=all-MiniLM-L6-v2
AI_PROVIDER=gemini
AI_API_KEY=your-api-key-here
AI_MODEL=gemini-2.0-flash
```

## Development

```bash
# Run all services locally
make docker-up

# Run tests
make test

# Generate proto code
make proto-generate

# Load real corpus data (archive.org / Project Gutenberg / arXiv)
make seed-books
```

## License

MIT
