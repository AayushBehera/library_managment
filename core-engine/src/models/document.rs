use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DocumentMetadata {
    pub id: String,
    pub title: String,
    pub authors: Vec<String>,
    pub source: String,
    pub source_url: Option<String>,
    pub doc_type: String,
    pub domain: String,
    pub language: String,
    pub file_type: String,
    pub created_at: i64,
    pub updated_at: i64,
    pub published_at: i64,
    pub tags: std::collections::HashMap<String, String>,
    pub status: String,
    pub trust_score: f64,
    pub abstract_text: Option<String>,
    pub references: Vec<String>,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct DocumentChunk {
    pub id: String,
    pub document_id: String,
    pub chunk_index: i32,
    pub content: String,
    pub embedding: Option<Vec<f32>>,
    pub metadata: std::collections::HashMap<String, String>,
}

impl Default for DocumentMetadata {
    fn default() -> Self {
        Self {
            id: String::new(),
            title: String::new(),
            authors: Vec::new(),
            source: String::new(),
            source_url: None,
            doc_type: "DOCUMENT".to_string(),
            domain: "general".to_string(),
            language: "en".to_string(),
            file_type: "txt".to_string(),
            created_at: 0,
            updated_at: 0,
            published_at: 0,
            tags: std::collections::HashMap::new(),
            status: "ACTIVE".to_string(),
            trust_score: 0.5,
            abstract_text: None,
            references: Vec::new(),
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_default_metadata() {
        let doc = DocumentMetadata::default();
        assert!(doc.id.is_empty());
        assert!(doc.title.is_empty());
        assert_eq!(doc.doc_type, "DOCUMENT");
        assert_eq!(doc.domain, "general");
        assert_eq!(doc.language, "en");
        assert_eq!(doc.trust_score, 0.5);
        assert_eq!(doc.status, "ACTIVE");
    }

    #[test]
    fn test_metadata_serialization() {
        let doc = DocumentMetadata {
            id: "test-1".to_string(),
            title: "Test".to_string(),
            ..Default::default()
        };

        let json = serde_json::to_string(&doc).unwrap();
        let deserialized: DocumentMetadata = serde_json::from_str(&json).unwrap();
        assert_eq!(deserialized.id, "test-1");
        assert_eq!(deserialized.title, "Test");
    }

    #[test]
    fn test_chunk_defaults() {
        let chunk = DocumentChunk {
            id: "c1".to_string(),
            document_id: "d1".to_string(),
            chunk_index: 0,
            content: "hello".to_string(),
            embedding: None,
            metadata: std::collections::HashMap::new(),
        };

        assert_eq!(chunk.id, "c1");
        assert_eq!(chunk.document_id, "d1");
        assert!(chunk.embedding.is_none());
    }
}
