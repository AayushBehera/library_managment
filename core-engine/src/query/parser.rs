/// Parse a search query into structured terms.
pub fn parse_query(query: &str) -> Vec<String> {
    query
        .to_lowercase()
        .split(|c: char| !c.is_alphanumeric() && c != '-')
        .filter(|s| s.len() > 1)
        .map(|s| s.to_string())
        .collect()
}

/// Expand query with synonyms (simple implementation).
pub fn expand_query(terms: &[String]) -> Vec<String> {
    let mut expanded: Vec<String> = terms.to_vec();

    for term in terms {
        match term.as_str() {
            "ml" | "machinelearning" => {
                expanded.push("machine learning".to_string());
                expanded.push("deep learning".to_string());
            }
            "ai" | "artificialintelligence" => {
                expanded.push("artificial intelligence".to_string());
                expanded.push("neural network".to_string());
            }
            "nlp" => {
                expanded.push("natural language processing".to_string());
                expanded.push("text mining".to_string());
            }
            "cv" => {
                expanded.push("computer vision".to_string());
                expanded.push("image recognition".to_string());
            }
            _ => {}
        }
    }

    expanded.sort();
    expanded.dedup();
    expanded
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_parse_query_basic() {
        let terms = parse_query("Hello World");
        assert_eq!(terms, vec!["hello", "world"]);
    }

    #[test]
    fn test_parse_query_filters_short() {
        let terms = parse_query("a is the");
        assert!(terms.is_empty());
    }

    #[test]
    fn test_parse_query_special_chars() {
        let terms = parse_query("search-engine: v2.0!");
        assert!(terms.contains(&"search-engine".to_string()));
        assert!(terms.contains(&"v2".to_string()));
    }

    #[test]
    fn test_expand_query_ml() {
        let terms = vec!["ml".to_string()];
        let expanded = expand_query(&terms);
        assert!(expanded.contains(&"machine learning".to_string()));
        assert!(expanded.contains(&"deep learning".to_string()));
    }

    #[test]
    fn test_expand_query_no_match() {
        let terms = vec!["python".to_string()];
        let expanded = expand_query(&terms);
        assert_eq!(expanded, vec!["python"]);
    }
}
