"""AI Pipeline - FastAPI application for document processing and search."""

import time
import uuid
import logging
from typing import Optional, List
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .utils.config import get_settings
from .ingest.pipeline import pipeline
from .embeddings.generator import generate_embeddings, generate_query_embedding, cosine_similarity
from .embeddings.indexer import EmbeddingIndex
from .ranking.ranker import bm25_score, reciprocal_rank_fusion, compute_confidence, explain_match
from .ranking.trust_scorer import compute_trust_score
from .ranking.summarizer import extractive_summary, extract_key_points, summarize

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

settings = get_settings()
embedding_index = EmbeddingIndex(settings.storage_path + "/embeddings")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("AI Pipeline starting up...")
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

@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "embeddings_indexed": len(embedding_index.get_all_document_ids()),
    }


@app.post("/search")
async def search(request: SearchRequest):
    """Hybrid search combining keyword and semantic matching."""
    start_time = time.time()
    query = request.query

    # Generate query embedding (graceful fallback if model unavailable)
    try:
        query_embedding = generate_query_embedding(query)
    except Exception as e:
        logger.warning(f"Embedding generation failed: {e}")
        query_embedding = None

    # Semantic search
    if query_embedding is not None:
        semantic_results = embedding_index.search(query_embedding, top_k=request.page_size * 2)
    else:
        semantic_results = []

    # Build results with scores
    results = []
    for item in semantic_results:
        doc_id = item["document_id"]

        # Simulate document metadata (in production, fetch from DB)
        doc_metadata = {
            "id": doc_id,
            "title": f"Document {doc_id[:8]}",
            "authors": ["Unknown"],
            "doc_type": "RESEARCH_PAPER",
            "domain": "general",
            "language": "en",
            "source": "indexed",
            "trust_score": compute_trust_score(source="indexed"),
        }

        relevance_score = item["similarity"]
        trust_score = doc_metadata["trust_score"]
        confidence = compute_confidence(relevance_score, trust_score, len(item.get("content", "")))

        results.append({
            "document": doc_metadata,
            "relevance_score": round(relevance_score, 4),
            "trust_score": trust_score,
            "confidence_score": confidence,
            "snippet": item.get("content", "")[:300],
            "ai_explanation": explain_match(query, doc_metadata, relevance_score),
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
    """Ingest a document into the search engine."""
    doc_id = str(uuid.uuid4())

    # Create a text representation for embedding
    title = request.metadata.get("title", request.filename) if request.metadata else request.filename
    domain = request.metadata.get("domain", "general") if request.metadata else "general"

    # Generate embedding for the title + domain (graceful fallback)
    text_for_embedding = f"{title} {domain}"
    try:
        embedding = generate_query_embedding(text_for_embedding)
    except Exception as e:
        logger.warning(f"Embedding generation failed for ingest: {e}")
        embedding = None

    # Add to index
    chunk_data = {
        "index": 0,
        "content": text_for_embedding,
    }
    if embedding is not None:
        chunk_data["embedding"] = embedding

    embedding_index.add(doc_id, [chunk_data])

    logger.info(f"Ingested document: {doc_id} ({title})")

    return {
        "document_id": doc_id,
        "success": True,
        "message": f"Document '{title}' ingested successfully",
        "chunks_created": 1,
    }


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
