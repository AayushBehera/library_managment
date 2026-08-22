.PHONY: all build dev-frontend dev-backend dev-ai dev-engine docker-up docker-down docker-logs test clean proto-generate seed

all: build

# ---------- Build ----------
build-frontend:
	cd frontend && npm ci && npm run build

build-backend:
	cd backend-api && mvn clean package -DskipTests

build-ai:
	cd ai-pipeline && pip install .

build-engine:
	cd core-engine && cargo build --release

build: build-frontend build-backend build-ai build-engine

# ---------- Run (dev) ----------
dev-frontend:
	cd frontend && npm run dev

dev-backend:
	cd backend-api && mvn spring-boot:run

dev-ai:
	cd ai-pipeline && uvicorn src.main:app --reload --port 8001

dev-engine:
	cd core-engine && cargo run

# ---------- Docker ----------
docker-up:
	docker compose up --build -d

docker-down:
	docker compose down

docker-logs:
	docker compose logs -f

# ---------- Test ----------
test-backend:
	cd backend-api && mvn test

test-engine:
	cd core-engine && cargo test

test-ai:
	cd ai-pipeline && pytest

test: test-backend test-engine test-ai

# ---------- Proto ----------
# Single source of truth: proto/search.proto
# Java and Rust compile it at build time; this target is for IDE support only:
proto-generate:
	mkdir -p backend-api/src/main/java/com/searchengine/proto
	protoc --java_out=backend-api/src/main/java proto/search.proto

# ---------- Seed ----------
# Fetch open corpora (archive.org / Project Gutenberg / arXiv) into the pipeline
seed-books:
	cd ai-pipeline && python -m src.sources --source all --limit 10

# Re-push the bundled dataset into the backend database
sync-dataset:
	curl -f -X POST http://localhost:8001/sync-dataset
