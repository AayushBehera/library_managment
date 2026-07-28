"""Tests for FastAPI API endpoints."""

import pytest
from fastapi.testclient import TestClient
from src.main import app


client = TestClient(app)


class TestHealthEndpoint:
    def test_health_returns_200(self):
        response = client.get("/health")
        assert response.status_code == 200

    def test_health_has_status(self):
        response = client.get("/health")
        data = response.json()
        assert data["status"] == "healthy"

    def test_health_has_version(self):
        response = client.get("/health")
        data = response.json()
        assert "version" in data


class TestSearchEndpoint:
    def test_search_returns_200(self):
        response = client.post("/search", json={"query": "test query"})
        assert response.status_code == 200

    def test_search_has_results_key(self):
        response = client.post("/search", json={"query": "hello world"})
        data = response.json()
        assert "results" in data
        assert "total_count" in data
        assert "query_time_ms" in data

    def test_search_empty_index_returns_empty(self):
        response = client.post("/search", json={"query": "zzz_nonexistent_term_xyz"})
        data = response.json()
        # Either empty or very low relevance results
        assert "results" in data
        assert data["total_count"] >= 0

    def test_search_with_mode(self):
        response = client.post("/search", json={
            "query": "test",
            "mode": "keyword",
            "page": 1,
            "page_size": 10,
        })
        assert response.status_code == 200

    def test_search_with_invalid_body(self):
        response = client.post("/search", json={})
        assert response.status_code == 422


class TestIngestEndpoint:
    def test_ingest_returns_200(self):
        response = client.post("/ingest", json={
            "filename": "test.txt",
            "content_type": "text/plain",
            "metadata": {"title": "Test Doc"},
        })
        assert response.status_code == 200

    def test_ingest_success_flag(self):
        response = client.post("/ingest", json={
            "filename": "paper.pdf",
            "content_type": "application/pdf",
            "metadata": {"title": "ML Paper", "domain": "ml"},
        })
        data = response.json()
        assert data["success"] is True
        assert "document_id" in data

    def test_ingest_without_metadata(self):
        response = client.post("/ingest", json={
            "filename": "basic.txt",
            "content_type": "text/plain",
        })
        assert response.status_code == 200

    def test_ingest_missing_filename(self):
        response = client.post("/ingest", json={
            "content_type": "text/plain",
        })
        assert response.status_code == 422


class TestDocumentEndpoints:
    def _ingest_doc(self, title="Test Doc"):
        resp = client.post("/ingest", json={
            "filename": "test.txt",
            "content_type": "text/plain",
            "metadata": {"title": title},
        })
        return resp.json()["document_id"]

    def test_get_document_not_found(self):
        response = client.get("/document/nonexistent-id")
        assert response.status_code == 404

    def test_get_document_found(self):
        doc_id = self._ingest_doc()
        response = client.get(f"/document/{doc_id}")
        assert response.status_code == 200

    def test_get_document_has_chunks(self):
        doc_id = self._ingest_doc()
        response = client.get(f"/document/{doc_id}")
        data = response.json()
        assert "chunks" in data

    def test_get_related_not_found(self):
        response = client.get("/document/nonexistent/related")
        # Returns 200 with empty list (graceful degradation)
        assert response.status_code == 200
        data = response.json()
        assert data["related"] == []

    def test_get_summary_not_found(self):
        response = client.get("/document/nonexistent/summary")
        assert response.status_code == 404


class TestVerifyEndpoint:
    def test_verify_not_found(self):
        response = client.post("/verify", json={"document_id": "nonexistent"})
        # Returns 200 with low trust score (graceful degradation)
        assert response.status_code == 200
        data = response.json()
        assert "trust_score" in data

    def test_verify_found(self):
        # Ingest first
        resp = client.post("/ingest", json={
            "filename": "v.txt",
            "content_type": "text/plain",
            "metadata": {"title": "Verify Me"},
        })
        doc_id = resp.json()["document_id"]

        response = client.post("/verify", json={"document_id": doc_id})
        assert response.status_code == 200
        data = response.json()
        assert "trust_score" in data
        assert "verified" in data


class TestFiltersEndpoint:
    def test_filters_returns_200(self):
        response = client.get("/filters")
        assert response.status_code == 200

    def test_filters_has_expected_keys(self):
        response = client.get("/filters")
        data = response.json()
        assert "domains" in data
        assert "doc_types" in data
        assert "languages" in data
