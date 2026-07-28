use serde::{Deserialize, Serialize};
use super::document::DocumentMetadata;

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SearchResult {
    pub document: DocumentMetadata,
    pub relevance_score: f64,
    pub trust_score: f64,
    pub confidence_score: f64,
    pub snippet: String,
    pub ai_explanation: String,
    pub related_doc_ids: Vec<String>,
    pub highlights: std::collections::HashMap<String, String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SearchResponse {
    pub results: Vec<SearchResult>,
    pub total_count: u32,
    pub page: u32,
    pub page_size: u32,
    pub query_id: String,
    pub query_time_ms: f64,
    pub suggested_queries: Vec<String>,
    pub facet_counts: std::collections::HashMap<String, i32>,
}
