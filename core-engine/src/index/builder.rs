use std::collections::HashMap;
use crate::models::document::{DocumentMetadata, DocumentChunk};

/// In-memory inverted index for fast keyword search.
#[derive(Debug, Clone)]
pub struct InvertedIndex {
    /// term -> (document_id, chunk_index, term_frequency)
    pub terms: HashMap<String, Vec<(String, i32, u32)>>,
    /// document_id -> document metadata
    pub documents: HashMap<String, DocumentMetadata>,
    /// document_id -> chunks
    pub chunks: HashMap<String, Vec<DocumentChunk>>,
    /// document_id -> total term count
    pub doc_lengths: HashMap<String, u32>,
    /// average document length
    pub avg_doc_length: f64,
    /// total document count
    pub doc_count: u64,
}

impl InvertedIndex {
    pub fn new() -> Self {
        Self {
            terms: HashMap::new(),
            documents: HashMap::new(),
            chunks: HashMap::new(),
            doc_lengths: HashMap::new(),
            avg_doc_length: 0.0,
            doc_count: 0,
        }
    }

    /// Index a document with its chunks.
    pub fn index_document(&mut self, metadata: DocumentMetadata, chunks: Vec<DocumentChunk>) {
        let doc_id = metadata.id.clone();
        let mut total_terms: u32 = 0;

        for chunk in &chunks {
            let terms = tokenize(&chunk.content);
            total_terms += terms.len() as u32;

            for (term, _pos) in &terms {
                self.terms
                    .entry(term.clone())
                    .or_insert_with(Vec::new)
                    .push((doc_id.clone(), chunk.chunk_index, 1));
            }
        }

        self.doc_lengths.insert(doc_id.clone(), total_terms);
        self.documents.insert(doc_id.clone(), metadata);
        self.chunks.insert(doc_id, chunks);

        self.doc_count += 1;
        self.recompute_avg_length();
    }

    /// Search the index by query terms.
    pub fn search(&self, query_terms: &[String], top_k: usize) -> Vec<(String, f64)> {
        let mut scores: HashMap<String, f64> = HashMap::new();
        let k1 = 1.5_f64;
        let b = 0.75_f64;

        for term in query_terms {
            if let Some(postings) = self.terms.get(term) {
                // Count term frequency per document
                let mut tf_map: HashMap<String, u32> = HashMap::new();
                for (doc_id, _chunk_idx, tf) in postings {
                    *tf_map.entry(doc_id.clone()).or_insert(0) += tf;
                }

                for (doc_id, tf) in tf_map {
                    let doc_len = self.doc_lengths.get(&doc_id).copied().unwrap_or(0) as f64;
                    let df = postings.len() as f64;
                    let idf = ((self.doc_count as f64 - df + 0.5) / (df + 0.5) + 1.0).ln();

                    let tf_component = (tf as f64 * (k1 + 1.0))
                        / (tf as f64 + k1 * (1.0 - b + b * doc_len / self.avg_doc_length));

                    let score = idf * tf_component;
                    *scores.entry(doc_id).or_insert(0.0) += score;
                }
            }
        }

        let mut results: Vec<(String, f64)> = scores.into_iter().collect();
        results.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap_or(std::cmp::Ordering::Equal));
        results.truncate(top_k);
        results
    }

    fn recompute_avg_length(&mut self) {
        if self.doc_lengths.is_empty() {
            self.avg_doc_length = 0.0;
            return;
        }
        let total: u64 = self.doc_lengths.values().map(|&l| l as u64).sum();
        self.avg_doc_length = total as f64 / self.doc_lengths.len() as f64;
    }
}

/// Tokenize text into lowercase terms.
fn tokenize(text: &str) -> Vec<(String, usize)> {
    text.to_lowercase()
        .split(|c: char| !c.is_alphanumeric())
        .filter(|s| s.len() > 2)
        .enumerate()
        .map(|(i, s)| (s.to_string(), i))
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    fn make_doc(id: &str, title: &str) -> DocumentMetadata {
        DocumentMetadata {
            id: id.to_string(),
            title: title.to_string(),
            ..Default::default()
        }
    }

    fn make_chunk(doc_id: &str, idx: i32, content: &str) -> DocumentChunk {
        DocumentChunk {
            id: format!("{}-{}", doc_id, idx),
            document_id: doc_id.to_string(),
            chunk_index: idx,
            content: content.to_string(),
            embedding: None,
            metadata: std::collections::HashMap::new(),
        }
    }

    #[test]
    fn test_new_index_is_empty() {
        let index = InvertedIndex::new();
        assert_eq!(index.doc_count, 0);
        assert!(index.terms.is_empty());
        assert!(index.documents.is_empty());
    }

    #[test]
    fn test_index_single_document() {
        let mut index = InvertedIndex::new();
        let doc = make_doc("d1", "Test Document");
        let chunks = vec![make_chunk("d1", 0, "hello world test")];

        index.index_document(doc, chunks);

        assert_eq!(index.doc_count, 1);
        assert!(index.documents.contains_key("d1"));
        assert!(index.terms.contains_key("hello"));
        assert!(index.terms.contains_key("world"));
        assert!(index.terms.contains_key("test"));
    }

    #[test]
    fn test_index_multiple_documents() {
        let mut index = InvertedIndex::new();

        index.index_document(
            make_doc("d1", "First"),
            vec![make_chunk("d1", 0, "python programming language")],
        );
        index.index_document(
            make_doc("d2", "Second"),
            vec![make_chunk("d2", 0, "java programming guide")],
        );

        assert_eq!(index.doc_count, 2);
        // "programming" appears in both docs
        let prog_postings = index.terms.get("programming").unwrap();
        assert_eq!(prog_postings.len(), 2);
    }

    #[test]
    fn test_search_finds_matching_documents() {
        let mut index = InvertedIndex::new();

        index.index_document(
            make_doc("d1", "Python Guide"),
            vec![make_chunk("d1", 0, "python is a programming language")],
        );
        index.index_document(
            make_doc("d2", "Java Guide"),
            vec![make_chunk("d2", 0, "java is a programming language")],
        );

        let results = index.search(&["python".to_string()], 10);
        assert_eq!(results.len(), 1);
        assert_eq!(results[0].0, "d1");
    }

    #[test]
    fn test_search_ranking() {
        let mut index = InvertedIndex::new();

        // Doc with "rust" mentioned once
        index.index_document(
            make_doc("d1", "Rust Intro"),
            vec![make_chunk("d1", 0, "rust is a systems language")],
        );
        // Doc with "rust" mentioned multiple times
        index.index_document(
            make_doc("d2", "Rust Advanced"),
            vec![make_chunk("d2", 0, "rust rust rust programming")],
        );

        let results = index.search(&["rust".to_string()], 10);
        assert_eq!(results.len(), 2);
        // d2 should rank higher due to higher term frequency
        assert_eq!(results[0].0, "d2");
    }

    #[test]
    fn test_search_no_match() {
        let mut index = InvertedIndex::new();
        index.index_document(
            make_doc("d1", "Python"),
            vec![make_chunk("d1", 0, "python language")],
        );

        let results = index.search(&["java".to_string()], 10);
        assert!(results.is_empty());
    }

    #[test]
    fn test_search_top_k_limits_results() {
        let mut index = InvertedIndex::new();

        for i in 0..10 {
            index.index_document(
                make_doc(&format!("d{}", i), &format!("Doc {}", i)),
                vec![make_chunk(&format!("d{}", i), 0, "common term here")],
            );
        }

        let results = index.search(&["common".to_string()], 3);
        assert_eq!(results.len(), 3);
    }

    #[test]
    fn test_tokenize_basic() {
        let terms = tokenize("Hello, World! Test-123");
        assert!(terms.iter().any(|(t, _)| t == "hello"));
        assert!(terms.iter().any(|(t, _)| t == "world"));
        assert!(terms.iter().any(|(t, _)| t == "test"));
    }

    #[test]
    fn test_tokenize_filters_short() {
        let terms = tokenize("a is the at an");
        assert!(terms.is_empty());
    }

    #[test]
    fn test_tokenize_lowercase() {
        let terms = tokenize("PYTHON Programming");
        assert!(terms.iter().any(|(t, _)| t == "python"));
        assert!(terms.iter().any(|(t, _)| t == "programming"));
    }

    #[test]
    fn test_avg_doc_length_computed() {
        let mut index = InvertedIndex::new();
        index.index_document(
            make_doc("d1", "A"),
            vec![make_chunk("d1", 0, "one two three")],
        );
        index.index_document(
            make_doc("d2", "B"),
            vec![make_chunk("d2", 0, "four five six seven eight")],
        );

        assert!(index.avg_doc_length > 0.0);
    }
}
