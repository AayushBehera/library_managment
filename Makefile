.PHONY: all build clean test docker-up docker-down

# Root Makefile for Search Engine

all: build

# ---------- Build ----------
build-frontend:
	cd frontend && npm install && npm run build

build-backend:
	cd backend-api && ./mvnw clean package -DskipTests

build-ai:
	cd ai-pipeline && pip install -e .

build-engine:
	cd core-engine && cargo build --release

build: build-frontend build-backend build-ai build-engine

# ---------- Run (dev) ----------
dev-frontend:
	cd frontend && npm run dev

dev-backend:
	cd backend-api && ./mvnw spring-boot:run

dev-ai:
	cd ai-pipeline && uvicorn src.main:app --reload --port 8001

dev-engine:
	cd core-engine && cargo run

# ---------- Docker ----------
docker-up:
	docker-compose up --build -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

# ---------- Test ----------
test-backend:
	cd backend-api && ./mvnw test

test-engine:
	cd core-engine && cargo test

test-ai:
	cd ai-pipeline && pytest

test: test-backend test-engine test-ai

# ---------- Clean ----------
clean:
	cd frontend && rm -rf .next out node_modules
	cd backend-api && rm -rf target
	cd core-engine && cargo clean
	cd ai-pipeline && rm -rf __pycache__ .pytest_cache *.egg-info

# ---------- Proto ----------
proto-generate:
	@echo "Generating protobuf code..."
	@mkdir -p backend-api/src/main/java/com/searchengine/proto
	@mkdir -p ai-pipeline/src/proto
	@mkdir -p core-engine/src/proto
	protoc --java_out=backend-api/src/main/java \
	       --python_out=ai-pipeline/src/proto \
	       --go_out=core-engine/src/proto \
	       proto/search.proto

# ---------- Seed ----------
seed:
	bash infra/scripts/seed.sh

# ---------- Setup ----------
setup:
	bash infra/scripts/setup.sh
