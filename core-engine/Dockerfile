# Build context: repository root (needs ../proto)
FROM rust:1.82-slim AS builder
WORKDIR /app/core-engine
COPY proto /app/proto
COPY core-engine/Cargo.toml core-engine/Cargo.lock* ./
RUN mkdir src && echo "fn main() {}" > src/main.rs && cargo build --release 2>/dev/null || true
COPY core-engine/build.rs .
COPY core-engine/src ./src
RUN touch build.rs && cargo build --release

FROM debian:bookworm-slim
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl && rm -rf /var/lib/apt/lists/*
RUN useradd -r -u 1001 appuser && mkdir -p /app/storage && chown -R appuser /app
USER appuser
WORKDIR /app
COPY --from=builder /app/core-engine/target/release/search-engine ./
EXPOSE 50051
CMD ["./search-engine"]
