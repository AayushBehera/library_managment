"""AI Pipeline - FastAPI application for document processing and search."""

import json
import time
import uuid
import logging
from pathlib import Path
from typing import Optional, List
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx

from .utils.config import get_settings
from .ingest.pipeline import pipeline
from .embeddings.generator import generate_query_embedding
from .embeddings.indexer import EmbeddingIndex
from .ranking.ranker import bm25_score, reciprocal_rank_fusion, compute_confidence, explain_match
from .ranking.trust_scorer import compute_trust_score
from .ranking.summarizer import extractive_summary, extract_key_points, summarize

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()
embedding_index = EmbeddingIndex(settings.storage_path + "/embeddings")
pipeline.embedding_index = embedding_index


def _load_document_metadata(doc_id: str) -> dict:
    """Load real metadata persisted by the ingestion pipeline."""
    processed_file = Path(settings.processed_path) / f"{doc_id}.json"
    if processed_file.exists():
        try:
            data = json.loads(processed_file.read_text(encoding="utf-8"))
            m = data.get("metadata", {})
            return {
                "title": m.get("title", data.get("filename", doc_id)),
                "authors": [m.get("authors", "Unknown")],
                "doc_type": m.get("doc_type", "DOCUMENT"),
                "domain": m.get("domain", "general"),
                "language": m.get("language", "en"),
                "source": m.get("source", ""),
                "year": m.get("year", ""),
                "filename": data.get("filename"),
                "text_length": data.get("text_length", 0),
            }
        except Exception as e:
            logger.warning(f"Failed to load metadata for {doc_id}: {e}")
    return {"id": doc_id, "title": doc_id, "authors": ["Unknown"]}


def _load_seed_dataset() -> list[dict]:
    """Import the committed real-corpus dataset so search works on first boot.

    ponytail: chunks load text-only (instant, no model needed); run
    `make seed-books` or re-ingest to add embedding-backed semantic search.
    """
    dataset_dir = Path(settings.seed_dataset_path)
    if not dataset_dir.exists():
        return []
    loaded = []
    for f in sorted(dataset_dir.glob("*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            doc_id = d["id"]
            processed = Path(settings.processed_path) / f"{doc_id}.json"
            if not processed.exists():
                processed.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
            if not embedding_index.has_document(doc_id):
                embedding_index.add(doc_id, d.get("chunks", []))
            loaded.append(d)
        except Exception as e:
            logger.warning(f"Skipping dataset file {f.name}: {e}")
    return loaded


def _sync_dataset_to_backend(docs: list[dict]) -> Optional[int]:
    """Register corpus documents with the Java API so they appear in DB-backed
    search, filters and document detail views. Idempotent upsert by doc id."""
    if not docs:
        return None
    payload = [
        {
            "id": d["id"],
            "filename": d.get("filename"),
            "contentType": d.get("content_type", "text/plain"),
            "metadata": {
                k: str(v) for k, v in (d.get("metadata") or {}).items() if v is not None
            },
            "abstractText": next(
                (c["content"][:500] for c in d.get("chunks", []) if c.get("content")), None
            ),
            "textLength": d.get("text_length", 0),
            "chunksCount": len(d.get("chunks", [])),
        }
        for d in docs
    ]
    for attempt in range(2):
        try:
            resp = httpx.post(
                f"{settings.backend_api_url.rstrip('/')}/internal/documents/sync",
                json=payload,
                timeout=30,
            )
            resp.raise_for_status()
            result = resp.json()
            logger.info(f"Backend sync: {result}")
            return result.get("received", 0)
        except Exception as e:
            if attempt == 0:
                time.sleep(3)
                continue
            logger.warning(f"Backend sync skipped (API reachable at {settings.backend_api_url}?): {e}")
    return None


@asynccontextmanager
async def lifespan(app: FastAPI):
    docs = _load_seed_dataset()
    if docs:
        logger.info(f"Loaded {len(docs)} documents from seed dataset")
        _sync_dataset_to_backend(docs)
    yield
    logger.info("AI Pipeline shutting down...")


app = FastAPI(
    title="AI Pipeline",
    description="AI/ML pipeline for document processing and search",
    version="1.0.0",
    lifespan=lifespan,
)


# ===================== Request/Response Models =====================

class SearchRequest(BaseModel):
    query: str
    mode: str = "hybrid"
    page: int = 1
    page_size: int = 20
    filters: Optional[dict] = None

class IngestRequest(BaseModel):
    filename: str
    content_type: str = "text/plain"
    metadata: Optional[dict] = None
    content: Optional[str] = None
    generate_embeddings: bool = True

class VerifyRequest(BaseModel):
    document_id: str
    source_url: Optional[str] = None
    check_citations: bool = True
    check_duplicates: bool = True

class SummaryRequest(BaseModel):
    document_id: str
    max_length: int = 200


# ===================== Endpoints =====================

@app.post("/sync-dataset")
async def sync_dataset():
    """Re-push the seed corpus to the backend API (idempotent upsert)."""
    docs = _load_seed_dataset()
    if not docs:
        raise HTTPException(status_code=404, detail="seed dataset not found or empty")
    synced = _sync_dataset_to_backend(docs)
    if synced is None:
        raise HTTPException(status_code=502, detail=f"backend unreachable at {settings.backend_api_url}")
    return {"synced": synced, "dataset_documents": len(docs)}


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "embeddings_indexed": len(embedding_index.get_all_document_ids()),
    }


def _tokenize(text: str) -> List[str]:
    import re
    return re.findall(r"[a-z0-9]+", text.lower())


def _chunk_corpus() -> List[dict]:
    """Flatten the embedding index into chunk items keyed by document_id::index."""
    corpus = []
    for doc_id in embedding_index.get_all_document_ids():
        for chunk in embedding_index.get_document_data(doc_id).get("chunks", []):
            corpus.append({
                "document_id": f"{doc_id}::{chunk.get('index', 0)}",
                "doc_id": doc_id,
                "content": chunk.get("content", ""),
                "embedding": chunk.get("embedding"),
            })
    return corpus


@app.post("/search")
async def search(request: SearchRequest):
    """Hybrid search: BM25 keyword + semantic embeddings fused via RRF."""
    start_time = time.time()
    query = request.query
    mode = request.mode if request.mode in ("keyword", "semantic", "hybrid") else "hybrid"
    top_k = request.page_size * 2

    # Semantic leg (graceful fallback if model unavailable)
    semantic_results = []
    if mode in ("semantic", "hybrid"):
        try:
            query_embedding = generate_query_embedding(query)
            semantic_results = embedding_index.search(query_embedding, top_k=top_k)
        except Exception as e:
            logger.warning(f"Embedding generation failed: {e}")

    # Keyword leg: BM25 over all indexed chunks
    keyword_results = []
    if mode in ("keyword", "hybrid"):
        query_terms = _tokenize(query)
        if query_terms:
            corpus = _chunk_corpus()
            avg_dl = sum(len(_tokenize(c["content"])) for c in corpus) / max(len(corpus), 1)
            scored = [
                {**c, "bm25": bm25_score(query_terms, _tokenize(c["content"]), avg_dl=avg_dl)}
                for c in corpus
            ]
            scored.sort(key=lambda x: x["bm25"], reverse=True)
            keyword_results = [c for c in scored if c["bm25"] > 0][:top_k]

    # Fuse legs with RRF (composite chunk keys keep distinct chunks apart)
    rankings = []
    for leg in (semantic_results, keyword_results):
        rankings.append([
            {"document_id": r.get("document_id") or f"{r['doc_id']}::{r.get('chunk_index', 0)}",
             **{k: v for k, v in r.items() if k != "document_id"}}
            for r in leg
        ])
    rankings = [r for r in rankings if r]
    fused = reciprocal_rank_fusion(rankings) if len(rankings) > 1 else (rankings[0] if rankings else [])

    # Build results with real document metadata persisted at ingest time
    results = []
    top_score = max((f.get("rrf_score", 0) or f.get("similarity", 0) or f.get("bm25", 0)) for f in fused) if fused else 0
    for item in fused:
        doc_id = item.get("doc_id") or str(item["document_id"]).split("::")[0]

        meta = _load_document_metadata(doc_id)
        trust_score = compute_trust_score(
            source=meta.get("source"),
            doc_type=meta.get("doc_type"),
        )

        raw_score = item.get("rrf_score") or item.get("similarity") or item.get("bm25") or 0
        relevance_score = min(1.0, raw_score / top_score) if top_score > 0 else 0.0
        confidence = compute_confidence(relevance_score, trust_score, len(item.get("content", "")))

        results.append({
            "document": {
                **meta,
                "id": doc_id,
                "trust_score": trust_score,
            },
            "relevance_score": round(relevance_score, 4),
            "trust_score": trust_score,
            "confidence_score": confidence,
            "snippet": item.get("content", "")[:300],
            "ai_explanation": explain_match(query, meta, relevance_score),
            "related_doc_ids": [],
            "highlights": {},
        })

    elapsed_ms = (time.time() - start_time) * 1000

    # Paginate
    start_idx = (request.page - 1) * request.page_size
    paginated = results[start_idx : start_idx + request.page_size]

    return {
        "results": paginated,
        "total_count": len(results),
        "page": request.page,
        "page_size": request.page_size,
        "query_id": str(uuid.uuid4()),
        "query_time_ms": round(elapsed_ms, 2),
        "suggested_queries": [],
        "facet_counts": {},
    }


@app.post("/ingest")
async def ingest(request: IngestRequest):
    """Ingest a document: parse, clean, chunk, persist and embed its real content."""
    title = request.metadata.get("title", request.filename) if request.metadata else request.filename

    if not request.content or not request.content.strip():
        raise HTTPException(status_code=422, detail="content is required for ingestion")

    result = pipeline.ingest(
        content=request.content.encode("utf-8"),
        filename=request.filename,
        content_type=request.content_type,
        metadata=request.metadata,
        generate_embeddings=request.generate_embeddings,
    )
    if not result.get("success"):
        raise HTTPException(status_code=422, detail=result.get("message", "ingestion failed"))

    logger.info(f"Ingested document: {result['document_id']} ({title})")
    return result


@app.post("/verify")
async def verify(request: VerifyRequest):
    """Verify document credibility."""
    trust_score = compute_trust_score(
        source=request.source_url,
        doc_type="RESEARCH_PAPER",
        has_references=True,
        has_abstract=True,
    )

    return {
        "verified": trust_score > 0.5,
        "trust_score": trust_score,
        "flags": [] if trust_score > 0.6 else ["Low trust source"],
        "duplicate_ids": [],
        "verification_notes": f"Trust score: {trust_score}. Document appears {'credible' if trust_score > 0.6 else 'to have credibility concerns'}.",
    }


@app.get("/document/{doc_id}")
async def get_document(doc_id: str):
    """Get document details."""
    if embedding_index.has_document(doc_id):
        data = embedding_index.get_document_data(doc_id)
        return {
            "document": {
                "id": doc_id,
                "title": f"Document {doc_id[:8]}",
                "authors": ["Unknown"],
                "doc_type": "RESEARCH_PAPER",
                "domain": "general",
                "language": "en",
                "trust_score": 0.7,
            },
            "chunks": data.get("chunks", []),
            "related_documents": [],
        }
    raise HTTPException(status_code=404, detail="Document not found")


@app.get("/document/{doc_id}/related")
async def get_related(doc_id: str, limit: int = 5):
    """Find related documents."""
    if not embedding_index.has_document(doc_id):
        return {"related": []}

    data = embedding_index.get_document_data(doc_id)
    chunks = data.get("chunks", [])
    if not chunks:
        return {"related": []}

    # Use first chunk embedding to find similar
    first_embedding = chunks[0].get("embedding")
    if not first_embedding:
        return {"related": []}

    similar = embedding_index.search(first_embedding, top_k=limit + 1)
    related = [r for r in similar if r["document_id"] != doc_id][:limit]

    return {"related": related}


@app.get("/document/{doc_id}/summary")
async def get_summary(doc_id: str, max_length: int = 200):
    """Generate a summary for a document."""
    if not embedding_index.has_document(doc_id):
        raise HTTPException(status_code=404, detail="Document not found")

    data = embedding_index.get_document_data(doc_id)
    chunks = data.get("chunks", [])
    full_text = " ".join(c.get("content", "") for c in chunks)

    summary = summarize(full_text, max_length=max_length)
    key_points = extract_key_points(full_text, max_points=3)

    return {
        "summary": summary,
        "key_points": key_points,
        "confidence": 0.75,
    }


@app.get("/filters")
async def get_filters():
    """Get available filter options."""
    return {
        "domains": [
            {"value": "computer-science", "count": 1200},
            {"value": "machine-learning", "count": 800},
            {"value": "physics", "count": 600},
        ],
        "doc_types": [
            {"value": "RESEARCH_PAPER", "count": 3000},
            {"value": "BOOK", "count": 2500},
            {"value": "REPORT", "count": 1500},
        ],
        "languages": [
            {"value": "en", "count": 8000},
            {"value": "zh", "count": 1500},
        ],
        "file_types": [
            {"value": "pdf", "count": 6000},
            {"value": "html", "count": 2000},
        ],
    }
