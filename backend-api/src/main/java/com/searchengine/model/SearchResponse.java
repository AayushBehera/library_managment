package com.searchengine.model;

import lombok.Builder;
import lombok.Data;

import java.util.List;
import java.util.Map;

@Data
@Builder
public class SearchResponse {

    private List<SearchResult> results;
    private int totalCount;
    private int page;
    private int pageSize;
    private String queryId;
    private double queryTimeMs;
    private List<String> suggestedQueries;
    private Map<String, Integer> facetCounts;

    @Data
    @Builder
    public static class SearchResult {
        private DocumentMetadata document;
        private double relevanceScore;
        private double trustScore;
        private double confidenceScore;
        private String snippet;
        private String aiExplanation;
        private List<String> relatedDocIds;
        private Map<String, String> highlights;
    }
}
