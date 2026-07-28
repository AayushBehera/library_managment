package com.searchengine.dto;

import lombok.Builder;
import lombok.Data;

import java.util.List;
import java.util.Map;

@Data
@Builder
public class SearchResultPageDto {
    private List<SearchResultDto> results;
    private int totalCount;
    private int page;
    private int pageSize;
    private String queryId;
    private double queryTimeMs;
    private List<String> suggestedQueries;
    private Map<String, Integer> facetCounts;
}
