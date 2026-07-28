#!/usr/bin/env bash
set -euo pipefail

echo "=== Seeding search engine with sample data ==="

API_URL="${API_URL:-http://localhost:8080}"

# Sample documents for ingestion
echo ""
echo "Ingesting sample research papers..."

curl -s -X POST "$API_URL/ingest" \
  -H "Content-Type: application/json" \
  -d '{
    "filename": "sample-ml-paper.pdf",
    "content_type": "application/pdf",
    "metadata": {
      "title": "Attention Is All You Need",
      "authors": "Vaswani et al.",
      "domain": "machine-learning",
      "doc_type": "RESEARCH_PAPER",
      "year": "2017",
      "source": "arxiv"
    }
  }' | python3 -m json.tool 2>/dev/null || echo "  (API not running - skipping)"

curl -s -X POST "$API_URL/ingest" \
  -H "Content-Type: application/json" \
  -d '{
    "filename": "python-cookbook.pdf",
    "content_type": "application/pdf",
    "metadata": {
      "title": "Python Cookbook",
      "authors": "David Beazley",
      "domain": "programming",
      "doc_type": "BOOK",
      "year": "2013",
      "source": "o-reilly"
    }
  }' | python3 -m json.tool 2>/dev/null || echo "  (API not running - skipping)"

echo ""
echo "=== Seed complete ==="
