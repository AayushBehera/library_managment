use std::sync::Arc;
use tokio::sync::RwLock;
use super::builder::InvertedIndex;
use crate::models::document::{DocumentMetadata, DocumentChunk};

/// Thread-safe index manager.
pub struct IndexManager {
    index: Arc<RwLock<InvertedIndex>>,
}

impl IndexManager {
    pub fn new() -> Self {
        Self {
            index: Arc::new(RwLock::new(InvertedIndex::new())),
        }
    }

    pub async fn index_document(&self, metadata: DocumentMetadata, chunks: Vec<DocumentChunk>) {
        let mut index = self.index.write().await;
        index.index_document(metadata, chunks);
    }

    pub async fn search(&self, query_terms: &[String], top_k: usize) -> Vec<(String, f64)> {
        let index = self.index.read().await;
        index.search(query_terms, top_k)
    }

    pub async fn get_document(&self, doc_id: &str) -> Option<DocumentMetadata> {
        let index = self.index.read().await;
        index.documents.get(doc_id).cloned()
    }

    pub async fn get_chunks(&self, doc_id: &str) -> Vec<DocumentChunk> {
        let index = self.index.read().await;
        index.chunks.get(doc_id).cloned().unwrap_or_default()
    }

    pub async fn doc_count(&self) -> u64 {
        let index = self.index.read().await;
        index.doc_count
    }
}
