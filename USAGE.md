# SearchEngine — Usage Manual

Complete guide for using the SearchEngine platform — as an end user, developer, or integrator.

---

## Table of Contents

1. [Using the Web Interface](#1-using-the-web-interface)
2. [API Reference](#2-api-reference)
3. [Search Guide](#3-search-guide)
4. [Document Management](#4-document-management)
5. [Filters and Facets](#5-filters-and-facets)
6. [Trust and Verification](#6-trust-and-verification)
7. [Integration Examples](#7-integration-examples)
8. [Advanced Usage](#8-advanced-usage)

---

## 1. Using the Web Interface

### Accessing the App

Open http://localhost:3000 in your browser.

### Performing a Search

1. Type your query in the search bar (natural language or keywords)
2. Select a search mode:
   - **Hybrid** — Best overall (combines keyword + semantic)
   - **Keyword** — Fast, exact term matching
   - **Semantic** — Meaning-based, finds related concepts
   - **Exact** — Strict phrase matching
3. Click **Search** or press Enter

### Reading Results

Each result card shows:
- **Title** — Document name
- **Authors** — Creator(s)
- **Type** — Research Paper, Book, Report, Code, etc.
- **Domain** — Subject area
- **Snippet** — Preview of matching content
- **Trust Score** — Source credibility (green = high, yellow = medium, red = low)
- **Confidence** — How well it matches your query
- **AI Explanation** — Why this result matched

### Using Filters

Click the **Filters** button to narrow results:
- Filter by domain (e.g., "computer-science", "medicine")
- Filter by document type (e.g., "RESEARCH_PAPER", "BOOK")
- Filter by language
- Filter by year range
- Set minimum trust score

### Viewing Document Details

Click any result to open the detail panel with three tabs:

| Tab | Content |
|-----|---------|
| **Overview** | Full metadata, authors, abstract, tags, source link |
| **Summary** | AI-generated summary with key points |
| **Verify** | Credibility check with trust score and flags |

---

## 2. API Reference

Base URL: `http://localhost:8080`

### POST /search

Search for documents using keyword, semantic, or hybrid search.

**Request:**
```json
{
  "query": "machine learning algorithms",
  "mode": "hybrid",
  "page": 1,
  "page_size": 20,
  "filters": {
    "domains": ["computer-science"],
    "doc_types": ["RESEARCH_PAPER"],
    "year_from": 2020,
    "min_trust_score": 0.6
  }
}
```

**Response:**
```json
{
  "results": [
    {
      "document": {
        "id": "doc-123",
        "title": "Deep Learning for NLP",
        "authors": ["Smith", "Jones"],
        "doc_type": "RESEARCH_PAPER",
        "domain": "machine-learning",
        "trust_score": 0.85
      },
      "relevance_score": 0.92,
      "trust_score": 0.85,
      "confidence_score": 0.88,
      "snippet": "We propose a novel approach to...",
      "ai_explanation": "This document is a strong match...",
      "related_doc_ids": ["doc-456", "doc-789"]
    }
  ],
  "total_count": 142,
  "page": 1,
  "page_size": 20,
  "query_id": "uuid-here",
  "query_time_ms": 45.2
}
```

### POST /semantic-search

Pure semantic (meaning-based) search. Same request format as `/search`.

```bash
curl -X POST http://localhost:8080/semantic-search \
  -H "Content-Type: application/json" \
  -d '{"query": "papers about transformer architectures", "page": 1, "page_size": 10}'
```

### POST /ingest

Upload a new document to the search engine.

**Request:**
```json
{
  "filename": "research-paper.pdf",
  "content_type": "application/pdf",
  "metadata": {
    "title": "Attention Is All You Need",
    "authors": "Vaswani et al.",
    "domain": "machine-learning",
    "doc_type": "RESEARCH_PAPER",
    "year": "2017",
    "source": "arxiv",
    "source_url": "https://arxiv.org/abs/1706.03762"
  }
}
```

**Response:**
```json
{
  "document_id": "generated-uuid",
  "success": true,
  "message": "Document ingested successfully",
  "chunks_created": 0
}
```

### GET /document/{id}

Retrieve full document details including chunks and metadata.

```bash
curl http://localhost:8080/document/doc-123
```

**Response:**
```json
{
  "document": {
    "id": "doc-123",
    "title": "Deep Learning for NLP",
    "authors": ["Smith", "Jones"],
    "doc_type": "RESEARCH_PAPER",
    "domain": "machine-learning",
    "trust_score": 0.85,
    "abstract_text": "This paper presents..."
  },
  "chunks": [
    {
      "id": "chunk-1",
      "document_id": "doc-123",
      "chunk_index": 0,
      "content": "First section of the document..."
    }
  ],
  "related_documents": []
}
```

### GET /document/{id}/related

Find documents related to a specific document.

```bash
curl "http://localhost:8080/document/doc-123/related?limit=5"
```

### GET /document/{id}/summary

Generate an AI summary of a document.

```bash
curl "http://localhost:8080/document/doc-123/summary?max_length=200"
```

**Response:**
```json
{
  "summary": "This paper proposes a new transformer architecture...",
  "key_points": [
    "Introduces self-attention mechanism",
    "Achieves state-of-the-art on WMT benchmarks",
    "Reduces training time by 60%"
  ],
  "confidence": 0.82
}
```

### POST /verify

Check document credibility and detect issues.

```json
{
  "document_id": "doc-123"
}
```

**Response:**
```json
{
  "verified": true,
  "trust_score": 0.85,
  "flags": [],
  "duplicate_ids": [],
  "verification_notes": "Document passes all credibility checks."
}
```

### GET /filters

Get available filter options with counts.

```bash
curl http://localhost:8080/filters
```

**Response:**
```json
{
  "domains": [
    {"value": "computer-science", "count": 1200},
    {"value": "machine-learning", "count": 800}
  ],
  "doc_types": [
    {"value": "RESEARCH_PAPER", "count": 3000},
    {"value": "BOOK", "count": 2500}
  ],
  "languages": [
    {"value": "en", "count": 8000}
  ]
}
```

### GET /health

Check service health.

```bash
curl http://localhost:8080/health
```

---

## 3. Search Guide

### Search Modes

| Mode | Best For | How It Works |
|------|----------|--------------|
| **Hybrid** | General use | Combines BM25 keyword matching + cosine semantic similarity via Reciprocal Rank Fusion |
| **Keyword** | Exact terms | Traditional inverted index search (fast, precise) |
| **Semantic** | Conceptual queries | Vector similarity using sentence embeddings (finds related meaning) |
| **Exact** | Specific phrases | Strict token matching without expansion |

### Query Tips

**Good queries:**
```
machine learning for image classification
how do transformers handle long sequences
legal implications of AI in healthcare
python async programming best practices
```

**Avoid:**
```
ai ml dl nlp cv                          # Too many abbreviations
the a is of in                           # Stop words only
x7j2k9l                                  # Random characters
```

### Query Expansion

The engine automatically expands certain abbreviations:

| Query Term | Expands To |
|-----------|------------|
| `ml` | machine learning, deep learning |
| `ai` | artificial intelligence, neural network |
| `nlp` | natural language processing, text mining |
| `cv` | computer vision, image recognition |

### Ranking Factors

Results are scored by:

1. **Relevance** — How well the content matches your query (0-1)
2. **Trust** — Source credibility based on known trusted sources (0-1)
3. **Confidence** — Combined score: `0.5 * relevance + 0.3 * trust + 0.2 * completeness`

---

## 4. Document Management

### Supported File Types

| Type | Extension | Parser |
|------|-----------|--------|
| PDF | `.pdf` | PyMuPDF |
| HTML | `.html`, `.htm` | BeautifulSoup / regex fallback |
| Word | `.docx` | python-docx |
| Text | `.txt`, `.md` | Direct read |
| Source Code | `.py`, `.js`, `.ts`, `.java`, `.rs`, `.go`, `.c`, `.cpp` | Structural extraction |

### Ingestion Pipeline

When you ingest a document:

```
Raw File → Parse → Clean → Chunk → Embed → Index
```

1. **Parse** — Extract text from file format
2. **Clean** — Normalize whitespace, remove artifacts
3. **Chunk** — Split into overlapping segments (~512 tokens each)
4. **Embed** — Generate vector representations (all-MiniLM-L6-v2)
5. **Index** — Add to inverted index + vector store

### Document Metadata

When ingesting, provide metadata for better search results:

```json
{
  "title": "Document Title",
  "authors": "Author Name(s)",
  "domain": "machine-learning",
  "doc_type": "RESEARCH_PAPER",
  "year": "2024",
  "source": "arxiv",
  "language": "en"
}
```

**Document types:** `RESEARCH_PAPER`, `BOOK`, `REPORT`, `ARTICLE`, `CODE`, `MANUAL`, `LEGAL`, `NOTE`, `THESIS`

**Domains:** `computer-science`, `machine-learning`, `physics`, `biology`, `mathematics`, `chemistry`, `engineering`, `literature`, `history`, `medicine`, `business`, `arts`, `social-science`, `education`, `general`

---

## 5. Filters and Facets

### Filter by Domain

```json
{"query": "neural networks", "filters": {"domains": ["computer-science", "machine-learning"]}}
```

### Filter by Document Type

```json
{"query": "transformer", "filters": {"doc_types": ["RESEARCH_PAPER"]}}
```

### Filter by Year

```json
{"query": "attention mechanism", "filters": {"year_from": 2020, "year_to": 2024}}
```

### Filter by Trust Score

```json
{"query": "quantum computing", "filters": {"min_trust_score": 0.7}}
```

### Combine Filters

```json
{
  "query": "deep learning",
  "mode": "hybrid",
  "filters": {
    "domains": ["machine-learning"],
    "doc_types": ["RESEARCH_PAPER", "THESIS"],
    "languages": ["en"],
    "year_from": 2020,
    "min_trust_score": 0.6
  }
}
```

---

## 6. Trust and Verification

### Trust Score Sources

The engine assigns trust scores based on known credible sources:

| Source | Base Score |
|--------|-----------|
| arxiv | 0.90 |
| IEEE | 0.95 |
| ACM | 0.95 |
| Nature | 0.95 |
| Science | 0.95 |
| Springer | 0.90 |
| PubMed | 0.90 |
| GitHub | 0.70 |
| Wikipedia | 0.60 |

### Trust Modifiers

Scores are adjusted by:
- **Document type** — Research papers get +0.1, notes get -0.1
- **References** — Having references adds +0.05
- **Abstract** — Having an abstract adds +0.02
- **Multiple authors** — Collaborative work adds up to +0.05
- **Recency** — Recent documents (3 years) get +0.03

### Verification Flags

When verifying a document, the system checks for:
- Low trust score
- No authors listed
- No source attribution
- No abstract available

---

## 7. Integration Examples

### Python Client

```python
import requests

API = "http://localhost:8080"

# Search
response = requests.post(f"{API}/search", json={
    "query": "transformer architectures",
    "mode": "hybrid",
    "page": 1,
    "page_size": 10
})
results = response.json()

for r in results["results"]:
    print(f"{r['document']['title']} (score: {r['confidence_score']:.2f})")

# Ingest
response = requests.post(f"{API}/ingest", json={
    "filename": "paper.pdf",
    "content_type": "application/pdf",
    "metadata": {
        "title": "My Paper",
        "authors": "Me",
        "domain": "machine-learning",
        "doc_type": "RESEARCH_PAPER"
    }
})
print(f"Ingested: {response.json()['document_id']}")
```

### JavaScript / TypeScript Client

```typescript
const API = "http://localhost:8080";

// Search
const searchResults = await fetch(`${API}/search`, {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    query: "transformer architectures",
    mode: "hybrid",
    page: 1,
    page_size: 10,
  }),
}).then((r) => r.json());

console.log(`Found ${searchResults.total_count} results`);
searchResults.results.forEach((r) => {
  console.log(`${r.document.title} — ${r.confidence_score}`);
});
```

### cURL Examples

```bash
# Search
curl -X POST http://localhost:8080/search \
  -H "Content-Type: application/json" \
  -d '{"query": "python async", "mode": "hybrid", "page": 1, "page_size": 5}'

# Ingest
curl -X POST http://localhost:8080/ingest \
  -H "Content-Type: application/json" \
  -d '{"filename": "notes.md", "content_type": "text/markdown", "metadata": {"title": "My Notes"}}'

# Get document
curl http://localhost:8080/document/B000001

# Get summary
curl "http://localhost:8080/document/B000001/summary?max_length=300"

# Verify
curl -X POST http://localhost:8080/verify \
  -H "Content-Type: application/json" \
  -d '{"document_id": "B000001"}'

# Get filters
curl http://localhost:8080/filters

# Health check
curl http://localhost:8080/health
```

---

## 8. Advanced Usage

### Multi-Mode Search

Combine modes for best results:

```python
# First: semantic search for broad matches
semantic = requests.post(f"{API}/semantic-search", json={
    "query": "attention mechanisms in neural networks",
    "page_size": 20
}).json()

# Then: keyword search for exact matches
keyword = requests.post(f"{API}/search", json={
    "query": "attention mechanisms",
    "mode": "keyword",
    "page_size": 20
}).json()

# Merge and deduplicate
seen = set()
combined = []
for r in semantic["results"] + keyword["results"]:
    if r["document"]["id"] not in seen:
        seen.add(r["document"]["id"])
        combined.append(r)
```

### Batch Ingestion

```python
import os

files = [
    {"path": "papers/paper1.pdf", "type": "application/pdf"},
    {"path": "papers/paper2.html", "type": "text/html"},
    {"path": "code/main.py", "type": "text/x-python"},
]

for f in files:
    with open(f["path"], "rb") as file:
        # Upload to ingestion endpoint
        requests.post(f"{API}/ingest", json={
            "filename": os.path.basename(f["path"]),
            "content_type": f["type"],
            "metadata": {"title": os.path.basename(f["path"])}
        })
```

### Comparison View

```python
# Get two documents
doc1 = requests.get(f"{API}/document/doc-id-1").json()
doc2 = requests.get(f"{API}/document/doc-id-2").json()

# Compare
print(f"Doc 1: {doc1['document']['title']}")
print(f"Doc 2: {doc2['document']['title']}")
print(f"Same domain: {doc1['document']['domain'] == doc2['document']['domain']}")
print(f"Trust comparison: {doc1['document']['trust_score']} vs {doc2['document']['trust_score']}")
```

### Finding Related Documents

```python
# Find documents similar to a given one
related = requests.get(f"{API}/document/doc-123/related?limit=5").json()

for doc in related["related"]:
    print(f"  → {doc['title']} ({doc['domain']})")
```

### Using the AI Pipeline Directly

The Python AI pipeline runs on port 8001 and can be used independently:

```bash
# Direct search
curl -X POST http://localhost:8001/search \
  -H "Content-Type: application/json" \
  -d '{"query": "deep learning", "mode": "semantic"}'

# Direct ingest
curl -X POST http://localhost:8001/ingest \
  -H "Content-Type: application/json" \
  -d '{"filename": "doc.txt", "content_type": "text/plain", "metadata": {"title": "Direct Ingest"}}'
```

### Using the Rust Core Directly

The Rust search core runs on port 50051:

```bash
# Direct search
curl -X POST http://localhost:50051/search \
  -H "Content-Type: application/json" \
  -d '{"query": "rust programming", "mode": "keyword", "page": 1, "page_size": 10}'

# Direct ingest
curl -X POST http://localhost:50051/ingest \
  -H "Content-Type: application/json" \
  -d '{"title": "Rust Guide", "content": "Rust is a systems programming language..."}'
```

---

## API Error Codes

| Code | Meaning | Action |
|------|---------|--------|
| 200 | Success | Request completed |
| 400 | Bad Request | Check request body format |
| 404 | Not Found | Document ID doesn't exist |
| 422 | Validation Error | Check required fields |
| 500 | Server Error | Check server logs |
| 503 | Service Unavailable | AI pipeline or search core is down |
