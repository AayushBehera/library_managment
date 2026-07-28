use serde::{Deserialize, Serialize};

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SearchQuery {
    pub query: String,
    pub mode: SearchMode,
    pub filters: Option<SearchFilters>,
    pub page: u32,
    pub page_size: u32,
}

#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub enum SearchMode {
    Keyword,
    Semantic,
    Hybrid,
    Exact,
}

impl SearchMode {
    pub fn from_str(s: &str) -> Self {
        match s.to_lowercase().as_str() {
            "keyword" => SearchMode::Keyword,
            "semantic" => SearchMode::Semantic,
            "hybrid" => SearchMode::Hybrid,
            "exact" => SearchMode::Exact,
            _ => SearchMode::Hybrid,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
pub struct SearchFilters {
    pub domains: Option<Vec<String>>,
    pub doc_types: Option<Vec<String>>,
    pub languages: Option<Vec<String>>,
    pub file_types: Option<Vec<String>>,
    pub authors: Option<Vec<String>>,
    pub year_from: Option<i32>,
    pub year_to: Option<i32>,
    pub min_trust_score: Option<f64>,
    pub min_relevance_score: Option<f64>,
    pub tags: Option<Vec<String>>,
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_search_mode_from_str_keyword() {
        assert_eq!(SearchMode::from_str("keyword"), SearchMode::Keyword);
        assert_eq!(SearchMode::from_str("KEYWORD"), SearchMode::Keyword);
    }

    #[test]
    fn test_search_mode_from_str_semantic() {
        assert_eq!(SearchMode::from_str("semantic"), SearchMode::Semantic);
    }

    #[test]
    fn test_search_mode_from_str_hybrid() {
        assert_eq!(SearchMode::from_str("hybrid"), SearchMode::Hybrid);
    }

    #[test]
    fn test_search_mode_from_str_exact() {
        assert_eq!(SearchMode::from_str("exact"), SearchMode::Exact);
    }

    #[test]
    fn test_search_mode_from_str_unknown() {
        assert_eq!(SearchMode::from_str("unknown"), SearchMode::Hybrid);
        assert_eq!(SearchMode::from_str(""), SearchMode::Hybrid);
    }

    #[test]
    fn test_search_query_serialization() {
        let query = SearchQuery {
            query: "test query".to_string(),
            mode: SearchMode::Hybrid,
            filters: None,
            page: 1,
            page_size: 20,
        };

        let json = serde_json::to_string(&query).unwrap();
        assert!(json.contains("test query"));
        assert!(json.contains("hybrid"));
    }

    #[test]
    fn test_search_filters_defaults() {
        let filters = SearchFilters {
            domains: None,
            doc_types: None,
            languages: None,
            file_types: None,
            authors: None,
            year_from: None,
            year_to: None,
            min_trust_score: None,
            min_relevance_score: None,
            tags: None,
        };

        assert!(filters.domains.is_none());
        assert!(filters.year_from.is_none());
    }
}
