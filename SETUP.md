# SearchEngine — Setup Guide

Complete instructions for setting up the SearchEngine platform on your machine.

---

## Table of Contents

1. [Prerequisites](#1-prerequisites)
2. [Quick Start (Docker)](#2-quick-start-docker)
3. [Manual Setup](#3-manual-setup)
4. [Service-by-Service Setup](#4-service-by-service-setup)
5. [Database Setup](#5-database-setup)
6. [Environment Variables](#6-environment-variables)
7. [Verifying the Installation](#7-verifying-the-installation)
8. [Troubleshooting](#8-troubleshooting)

---

## 1. Prerequisites

### Required

| Tool | Version | Purpose |
|------|---------|---------|
| **Docker** | 24+ | Container runtime (recommended path) |
| **Docker Compose** | 2.20+ | Multi-service orchestration |

### For Manual Setup

| Tool | Version | Service |
|------|---------|---------|
| **Node.js** | 18+ | Frontend |
| **npm** | 9+ | Frontend package manager |
| **Java JDK** | 21 | API Gateway |
| **Maven** | 3.9+ | Java build tool |
| **Python** | 3.11+ | AI Pipeline |
| **pip** | 23+ | Python package manager |
| **Rust** | 1.75+ | Core Search Engine |
| **Cargo** | 1.75+ | Rust build tool |
| **PostgreSQL** | 14+ | Database |
| **Redis** | 7+ | Caching |
| **Protobuf compiler** | 25+ | gRPC code generation (optional) |

### Check Your Tools

```bash
# Docker
docker --version
docker compose version

# Manual setup tools
node --version
java --version
python3 --version
rustc --version
psql --version
redis-cli --version
```

---

## 2. Quick Start (Docker)

The fastest way to get everything running:

```bash
# Clone the repository
git clone <your-repo-url>
cd library_managment-main

# Start all services
docker compose up --build -d

# Check status
docker compose ps
```

This starts 6 services:

| Service | URL | Description |
|---------|-----|-------------|
| Frontend | http://localhost:3000 | Next.js web app |
| API Gateway | http://localhost:8080 | Java Spring Boot REST API |
| AI Pipeline | http://localhost:8001 | Python FastAPI ML service |
| Search Core | http://localhost:50051 | Rust HTTP search engine |
| PostgreSQL | localhost:5432 | Primary database |
| Redis | localhost:6379 | Cache layer |

### View Logs

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend-api
docker compose logs -f ai-pipeline
docker compose logs -f core-engine
```

### Stop Services

```bash
docker compose down

# Remove volumes (fresh start)
docker compose down -v
```

---

## 3. Manual Setup

For development without Docker:

### Step 1: Start Infrastructure

PostgreSQL and Redis must be running. If you have Docker:

```bash
docker compose up -d postgres redis
```

Or install natively:

```bash
# PostgreSQL
sudo apt install postgresql postgresql-client   # Ubuntu/Debian
brew install postgresql@16                       # macOS

# Redis
sudo apt install redis-server                   # Ubuntu/Debian
brew install redis                               # macOS
```

Create the database:

```bash
psql -U postgres -c "CREATE USER search WITH PASSWORD 'search';"
psql -U postgres -c "CREATE DATABASE searchdb OWNER search;"
```

### Step 2: Start Core Engine (Rust)

```bash
cd core-engine
cargo build --release
cargo run --release
```

The search core starts on port 50051.

### Step 3: Start AI Pipeline (Python)

```bash
cd ai-pipeline

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate        # Linux/macOS
# .venv\Scripts\activate         # Windows

# Install dependencies
pip install .

# Start the server
uvicorn src.main:app --reload --host 0.0.0.0 --port 8001
```

The AI pipeline starts on port 8001.

### Step 4: Start API Gateway (Java)

```bash
cd backend-api

# Using Maven wrapper (if available)
mvn spring-boot:run

# Or using system Maven
mvn spring-boot:run
```

The API gateway starts on port 8080.

### Step 5: Start Frontend (Next.js)

```bash
cd frontend

# Install dependencies
npm install

# Development mode
npm run dev

# Production build
npm run build
npm start
```

The frontend starts on port 3000.

---

## 4. Service-by-Service Setup

### Frontend (Next.js + TypeScript + Tailwind)

```bash
cd frontend

# Install
npm install

# Development (with hot reload)
npm run dev

# Build for production
npm run build

# Start production server
npm start

# Lint
npm run lint
```

**Environment variables** (create `frontend/.env.local`):

```
NEXT_PUBLIC_API_URL=http://localhost:8080
```

### API Gateway (Java Spring Boot)

```bash
cd backend-api

# Build
mvn clean package

# Run
mvn spring-boot:run

# Run tests
mvn test

# Build fat JAR
mvn clean package -DskipTests
java -jar target/search-engine-api-1.0.0.jar
```

**Key endpoints:**
- `GET /health` — Health check
- `POST /search` — Search documents
- `POST /semantic-search` — AI-powered search
- `POST /ingest` — Upload document
- `GET /document/{id}` — Get document
- `GET /filters` — Get filter options

### AI Pipeline (Python FastAPI)

```bash
cd ai-pipeline

# Install with optional dependencies
pip install -e ".[dev]"

# Run with auto-reload
uvicorn src.main:app --reload --port 8001

# Run tests
pytest tests/ -v

# Run specific test module
pytest tests/test_ranking.py -v
```

**Optional GPU support** (for faster embeddings):

```bash
# Install PyTorch with CUDA
pip install torch --index-url https://download.pytorch.org/whl/cu121
```

### Core Engine (Rust)

```bash
cd core-engine

# Build (debug)
cargo build

# Build (optimized)
cargo build --release

# Run
cargo run --release

# Run tests
cargo test

# Run with logging
RUST_LOG=info cargo run --release
```

---

## 5. Database Setup

### Automatic (Flyway)

The Java API gateway runs Flyway migrations automatically on startup. The schema is created in:

```
backend-api/src/main/resources/db/migration/V1__init_schema.sql
```

### Manual Setup

```bash
psql -U search -d searchdb -f backend-api/src/main/resources/db/migration/V1__init_schema.sql
```

### Load Real Data

Ingest real public-domain books and papers from archive.org, Project Gutenberg, and arXiv:

```bash
make seed-books
# or with custom query/limit
cd ai-pipeline && python -m src.sources --source gutenberg --query "fiction" --limit 20
```

To ingest a single document via the API (full text is processed — parsed, chunked, embedded):

```bash
curl -X POST http://localhost:8080/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "filename": "attention.txt",
    "content_type": "text/plain",
    "content": "Full document text goes here...",
    "metadata": {
      "title": "Attention Is All You Need",
      "authors": "Vaswani et al.",
      "domain": "machine-learning",
      "doc_type": "RESEARCH_PAPER",
      "year": "2017",
      "source": "arxiv"
    }
  }'
```

### Database Schema

```sql
-- Core tables
documents           -- Document metadata (id, title, domain, trust_score, ...)
document_authors    -- Author names per document
document_tags       -- Key-value tags per document
document_chunks     -- Text chunks with optional embeddings
```

---

## 6. Environment Variables

### API Gateway (Java)

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `jdbc:postgresql://localhost:5432/searchdb` | PostgreSQL connection |
| `DB_USERNAME` | `search` | Database user |
| `DB_PASSWORD` | `search` | Database password |
| `REDIS_HOST` | `localhost` | Redis host |
| `REDIS_PORT` | `6379` | Redis port |
| `AI_PIPELINE_URL` | `http://localhost:8001` | Python AI service URL |
| `CORE_ENGINE_URL` | `localhost:50051` | Rust search core address |
| `SPRING_PROFILES_ACTIVE` | `dev` | Active Spring profile |

### AI Pipeline (Python)

| Variable | Default | Description |
|----------|---------|-------------|
| `DATABASE_URL` | `postgresql://search:search@localhost:5432/searchdb` | PostgreSQL connection |
| `REDIS_URL` | `redis://localhost:6379` | Redis connection |
| `CORE_ENGINE_URL` | `http://localhost:50051` | Rust search core URL |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Sentence-transformers model |
| `STORAGE_PATH` | `storage` | Local storage directory |

### Core Engine (Rust)

| Variable | Default | Description |
|----------|---------|-------------|
| `STORAGE_PATH` | `storage` | Data storage root |
| `INDEX_PATH` | `storage/indexes` | Index files location |
| `VECTOR_PATH` | `storage/vectors` | Vector files location |
| `RUST_LOG` | `info` | Log level |

### Frontend (Next.js)

| Variable | Default | Description |
|----------|---------|-------------|
| `NEXT_PUBLIC_API_URL` | `http://localhost:8080` | Backend API URL |

---

## 7. Verifying the Installation

### Health Checks

```bash
# API Gateway
curl http://localhost:8080/health

# AI Pipeline
curl http://localhost:8001/health

# Core Engine
curl http://localhost:50051/health

# Frontend
curl -s http://localhost:3000 | head -5
```

### Test Search

```bash
# Search via API Gateway
curl -X POST http://localhost:8080/search \
  -H "Content-Type: application/json" \
  -d '{"query": "python", "mode": "hybrid", "page": 1, "page_size": 5}'

# Search directly via AI Pipeline
curl -X POST http://localhost:8001/search \
  -H "Content-Type: application/json" \
  -d '{"query": "machine learning", "mode": "semantic"}'
```

### Test Ingestion

```bash
curl -X POST http://localhost:8080/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "filename": "test.txt",
    "content_type": "text/plain",
    "metadata": {"title": "Test Document", "domain": "testing"}
  }'
```

### Test Filters

```bash
curl http://localhost:8080/filters
```

### Run Test Suites

```bash
# Python tests (57 tests)
cd ai-pipeline && pytest tests/ -v

# Frontend build check
cd frontend && npm run build

# Rust tests (requires Rust toolchain)
cd core-engine && cargo test
```

---

## 8. Troubleshooting

### Port Conflicts

```bash
# Check what's using a port
lsof -i :8080          # macOS/Linux
netstat -ano | findstr :8080   # Windows

# Kill the process
kill -9 <PID>
```

### Database Connection Failed

```bash
# Check PostgreSQL is running
pg_isready -h localhost -p 5432

# Check credentials
psql -U search -d searchdb -c "SELECT 1;"

# Reset database
dropdb searchdb && createdb searchdb -U search
```

### Redis Connection Failed

```bash
# Check Redis is running
redis-cli ping

# Should return: PONG
```

### Python Module Not Found

```bash
# Ensure you're in the virtual environment
source ai-pipeline/.venv/bin/activate

# Reinstall dependencies
cd ai-pipeline && pip install .
```

### Java Build Fails

```bash
# Check Java version (needs 21+)
java -version

# Clean and rebuild
cd backend-api
mvn clean install
```

### Rust Build Fails

```bash
# Update Rust
rustup update

# Clean and rebuild
cd core-engine
cargo clean
cargo build --release
```

### Frontend Build Errors

```bash
cd frontend

# Clear cache
rm -rf node_modules .next

# Reinstall
npm install

# Rebuild
npm run build
```

### Docker Issues

```bash
# Rebuild from scratch
docker compose down -v
docker compose up --build

# Check container logs
docker compose logs <service-name>

# Enter a running container
docker compose exec backend-api bash
```

---

## Development Workflow

### Recommended Development Order

1. Start infrastructure: `docker compose up -d postgres redis`
2. Start Rust core: `cd core-engine && cargo run --release`
3. Start Python AI: `cd ai-pipeline && uvicorn src.main:app --reload --port 8001`
4. Start Java API: `cd backend-api && mvn spring-boot:run`
5. Start Frontend: `cd frontend && npm run dev`

### Making Changes

- **Frontend**: Edit files in `frontend/src/` — hot reloads automatically
- **Java API**: Edit files in `backend-api/src/` — Spring DevTools auto-restarts
- **Python AI**: Edit files in `ai-pipeline/src/` — uvicorn auto-reloads
- **Rust Core**: Edit files in `core-engine/src/` — must recompile manually

### Running Tests

```bash
# All Python tests
cd ai-pipeline && pytest tests/ -v

# Specific test file
cd ai-pipeline && pytest tests/test_ranking.py -v

# Frontend lint
cd frontend && npm run lint

# Rust tests
cd core-engine && cargo test
```
