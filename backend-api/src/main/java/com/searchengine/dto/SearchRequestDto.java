package com.searchengine.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Positive;
import lombok.Data;

import java.util.List;

@Data
public class SearchRequestDto {

    @NotBlank(message = "Query must not be blank")
    private String query;

    private String mode = "hybrid";

    private SearchFiltersDto filters;

    @Positive(message = "Page must be positive")
    private int page = 1;

    private int pageSize = 20;

    private String userId;

    @Data
    public static class SearchFiltersDto {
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
