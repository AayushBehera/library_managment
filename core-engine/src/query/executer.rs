use crate::index::manager::IndexManager;
use crate::models::query::{SearchQuery, SearchMode};
use crate::models::result::{SearchResult, SearchResponse};
use super::parser::{parse_query, expand_query};

/// Execute a search query against the index.
pub async fn execute_search(
    manager: &IndexManager,
    query: &SearchQuery,
) -> SearchResponse {
    let start = std::time::Instant::now();

    let terms = parse_query(&query.query);
    let expanded = expand_query(&terms);

    let top_k = (query.page * query.page_size + query.page_size) as usize;

    // Get keyword results
    let keyword_results = match query.mode {
        SearchMode::Keyword | SearchMode::Exact => {
            manager.search(&terms, top_k).await
        }
        SearchMode::Hybrid | SearchMode::Semantic => {
            manager.search(&expanded, top_k).await
        }
    };

    // Build search results
    let mut results: Vec<SearchResult> = Vec::new();

    for (doc_id, score) in &keyword_results {
        if let Some(doc) = manager.get_document(doc_id).await {
            let chunks = manager.get_chunks(doc_id).await;
            let snippet = chunks.first()
                .map(|c| c.content.chars().take(300).collect::<String>())
                .unwrap_or_default();

            results.push(SearchResult {
                document: doc.clone(),
                relevance_score: *score,
                trust_score: doc.trust_score,
                confidence_score: compute_confidence(*score, doc.trust_score),
                snippet,
                ai_explanation: String::new(),
                related_doc_ids: Vec::new(),
                highlights: std::collections::HashMap::new(),
            });
        }
    }

    // Paginate
    let total = results.len() as u32;
    let start_idx = ((query.page - 1) * query.page_size) as usize;
    let end_idx = (start_idx + query.page_size as usize).min(results.len());
    results = if start_idx < results.len() {
        results.drain(start_idx..end_idx).collect()
    } else {
        Vec::new()
    };

    let elapsed = start.elapsed().as_secs_f64() * 1000.0;

    SearchResponse {
        results,
        total_count: total,
        page: query.page,
        page_size: query.page_size,
        query_id: uuid::Uuid::new_v4().to_string(),
        query_time_ms: elapsed,
        suggested_queries: Vec::new(),
        facet_counts: std::collections::HashMap::new(),
    }
}

fn compute_confidence(relevance: f64, trust: f64) -> f64 {
    (0.5 * relevance + 0.3 * trust + 0.2 * 0.8).min(1.0)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::index::manager::IndexManager;
    use crate::models::document::{DocumentMetadata, DocumentChunk};

    fn make_manager() -> IndexManager {
        IndexManager::new()
    }

    fn make_doc(id: &str, title: &str) -> DocumentMetadata {
        DocumentMetadata {
            id: id.to_string(),
            title: title.to_string(),
            ..Default::default()
        }
    }

    fn make_chunk(doc_id: &str, content: &str) -> DocumentChunk {
        DocumentChunk {
            id: format!("{}-0", doc_id),
            document_id: doc_id.to_string(),
            chunk_index: 0,
            content: content.to_string(),
            embedding: None,
            metadata: std::collections::HashMap::new(),
        }
    }

    #[tokio::test]
    async fn test_execute_search_empty_index() {
        let manager = make_manager();
        let query = SearchQuery {
            query: "test".to_string(),
            mode: SearchMode::Keyword,
            filters: None,
            page: 1,
            page_size: 10,
        };

        let response = execute_search(&manager, &query).await;
        assert_eq!(response.total_count, 0);
        assert!(response.results.is_empty());
    }

    #[tokio::test]
    async fn test_execute_search_with_results() {
        let manager = make_manager();
        manager.index_document(
            make_doc("d1", "Python Guide"),
            vec![make_chunk("d1", "python is a programming language")],
        ).await;
        manager.index_document(
            make_doc("d2", "Java Guide"),
            vec![make_chunk("d2", "java is a programming language")],
        ).await;

        let query = SearchQuery {
            query: "python".to_string(),
            mode: SearchMode::Keyword,
            filters: None,
            page: 1,
            page_size: 10,
        };

        let response = execute_search(&manager, &query).await;
        assert!(response.total_count > 0);
        assert!(!response.results.is_empty());
    }

    #[tokio::test]
    async fn test_execute_search_pagination() {
        let manager = make_manager();
        for i in 0..5 {
            manager.index_document(
                make_doc(&format!("d{}", i), &format!("Doc {}", i)),
                vec![make_chunk(&format!("d{}", i), "common search term")],
            ).await;
        }

        let query = SearchQuery {
            query: "common".to_string(),
            mode: SearchMode::Keyword,
            filters: None,
            page: 1,
            page_size: 2,
        };

        let response = execute_search(&manager, &query).await;
        assert!(response.results.len() <= 2);
        assert!(response.total_count > 0);
    }

    #[tokio::test]
    async fn test_execute_search_generates_query_id() {
        let manager = make_manager();
        let query = SearchQuery {
            query: "test".to_string(),
            mode: SearchMode::Hybrid,
            filters: None,
            page: 1,
            page_size: 10,
        };

        let response = execute_search(&manager, &query).await;
        assert!(!response.query_id.is_empty());
    }

    #[tokio::test]
    async fn test_execute_search_hybrid_mode() {
        let manager = make_manager();
        manager.index_document(
            make_doc("d1", "ML Paper"),
            vec![make_chunk("d1", "machine learning deep learning")],
        ).await;

        let query = SearchQuery {
            query: "ml".to_string(),
            mode: SearchMode::Hybrid,
            filters: None,
            page: 1,
            page_size: 10,
        };

        let response = execute_search(&manager, &query).await;
        // Hybrid mode expands "ml" to include "machine learning" etc.
        assert!(response.total_count > 0);
    }

    #[test]
    fn test_compute_confidence_values() {
        let c = compute_confidence(1.0, 1.0);
        assert!(c > 0.8);

        let c = compute_confidence(0.0, 0.0);
        assert!(c > 0.0); // base component
        assert!(c <= 1.0);
    }
}
