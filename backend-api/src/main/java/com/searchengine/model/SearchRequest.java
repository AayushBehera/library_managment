package com.searchengine.model;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Positive;
import lombok.Data;

import java.util.List;

@Data
public class SearchRequest {

    @NotBlank(message = "Query is required")
    private String query;

    private String mode = "hybrid";

    private SearchFilters filters;

    @Positive
    private int page = 1;

    @Positive
    private int pageSize = 20;

    private String userId;

    @Data
    public static class SearchFilters {
        private List<String> domains;
        private List<String> docTypes;
        private List<String> languages;
        private List<String> fileTypes;
        private List<String> authors;
        private Integer yearFrom;
        private Integer yearTo;
        private Double minTrustScore;
        private Double minRelevanceScore;
        private List<String> tags;
    }
}
