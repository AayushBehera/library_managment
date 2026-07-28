use std::path::PathBuf;
use crate::models::document::{DocumentMetadata, DocumentChunk};

/// Persistent document storage backed by JSON files.
pub struct DocumentStore {
    base_path: PathBuf,
}

impl DocumentStore {
    pub fn new(base_path: &str) -> Self {
        let path = PathBuf::from(base_path);
        std::fs::create_dir_all(&path).ok();
        Self { base_path: path }
    }

    pub fn save_document(&self, metadata: &DocumentMetadata, chunks: &[DocumentChunk]) -> Result<(), String> {
        let doc_dir = self.base_path.join(&metadata.id);
        std::fs::create_dir_all(&doc_dir).map_err(|e| e.to_string())?;

        let meta_json = serde_json::to_string_pretty(metadata).map_err(|e| e.to_string())?;
        std::fs::write(doc_dir.join("metadata.json"), meta_json).map_err(|e| e.to_string())?;

        let chunks_json = serde_json::to_string_pretty(chunks).map_err(|e| e.to_string())?;
        std::fs::write(doc_dir.join("chunks.json"), chunks_json).map_err(|e| e.to_string())?;

        Ok(())
    }

    pub fn load_document(&self, doc_id: &str) -> Result<(DocumentMetadata, Vec<DocumentChunk>), String> {
        let doc_dir = self.base_path.join(doc_id);

        let meta_bytes = std::fs::read(doc_dir.join("metadata.json")).map_err(|e| e.to_string())?;
        let metadata: DocumentMetadata = serde_json::from_slice(&meta_bytes).map_err(|e| e.to_string())?;

        let chunks_bytes = std::fs::read(doc_dir.join("chunks.json")).map_err(|e| e.to_string())?;
        let chunks: Vec<DocumentChunk> = serde_json::from_slice(&chunks_bytes).map_err(|e| e.to_string())?;

        Ok((metadata, chunks))
    }

    pub fn list_documents(&self) -> Vec<String> {
        std::fs::read_dir(&self.base_path)
            .map(|entries| {
                entries
                    .filter_map(|e| e.ok())
                    .filter(|e| e.path().is_dir())
                    .filter_map(|e| e.file_name().into_string().ok())
                    .collect()
            })
            .unwrap_or_default()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn temp_dir() -> String {
        let dir = std::env::temp_dir().join(format!("search_test_{}", uuid::Uuid::new_v4()));
        dir.to_string_lossy().to_string()
    }

    fn make_doc(id: &str) -> DocumentMetadata {
        DocumentMetadata {
            id: id.to_string(),
            title: format!("Test Doc {}", id),
            ..Default::default()
        }
    }

    fn make_chunk(doc_id: &str, idx: i32) -> DocumentChunk {
        DocumentChunk {
            id: format!("{}-{}", doc_id, idx),
            document_id: doc_id.to_string(),
            chunk_index: idx,
            content: format!("Content for chunk {}", idx),
            embedding: None,
            metadata: std::collections::HashMap::new(),
        }
    }

    #[test]
    fn test_save_and_load_document() {
        let dir = temp_dir();
        let store = DocumentStore::new(&dir);

        let doc = make_doc("doc1");
        let chunks = vec![make_chunk("doc1", 0), make_chunk("doc1", 1)];

        store.save_document(&doc, &chunks).unwrap();

        let (loaded_meta, loaded_chunks) = store.load_document("doc1").unwrap();
        assert_eq!(loaded_meta.id, "doc1");
        assert_eq!(loaded_meta.title, "Test Doc doc1");
        assert_eq!(loaded_chunks.len(), 2);
        assert_eq!(loaded_chunks[0].chunk_index, 0);
        assert_eq!(loaded_chunks[1].chunk_index, 1);

        // Cleanup
        std::fs::remove_dir_all(&dir).ok();
    }

    #[test]
    fn test_load_nonexistent_document() {
        let dir = temp_dir();
        let store = DocumentStore::new(&dir);

        let result = store.load_document("nonexistent");
        assert!(result.is_err());

        std::fs::remove_dir_all(&dir).ok();
    }

    #[test]
    fn test_list_documents() {
        let dir = temp_dir();
        let store = DocumentStore::new(&dir);

        store.save_document(&make_doc("a"), &vec![]).unwrap();
        store.save_document(&make_doc("b"), &vec![]).unwrap();

        let docs = store.list_documents();
        assert!(docs.contains(&"a".to_string()));
        assert!(docs.contains(&"b".to_string()));

        std::fs::remove_dir_all(&dir).ok();
    }

    #[test]
    fn test_list_empty_store() {
        let dir = temp_dir();
        let store = DocumentStore::new(&dir);

        let docs = store.list_documents();
        assert!(docs.is_empty());

        std::fs::remove_dir_all(&dir).ok();
    }

    #[test]
    fn test_save_overwrites_existing() {
        let dir = temp_dir();
        let store = DocumentStore::new(&dir);

        let mut doc = make_doc("doc1");
        store.save_document(&doc, &vec![make_chunk("doc1", 0)]).unwrap();

        doc.title = "Updated Title".to_string();
        store.save_document(&doc, &vec![]).unwrap();

        let (loaded, chunks) = store.load_document("doc1").unwrap();
        assert_eq!(loaded.title, "Updated Title");
        assert!(chunks.is_empty());

        std::fs::remove_dir_all(&dir).ok();
    }
}
