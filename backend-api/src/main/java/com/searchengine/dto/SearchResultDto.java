package com.searchengine.dto;

import lombok.Builder;
import lombok.Data;

import java.util.List;
import java.util.Map;

@Data
@Builder
public class SearchResultDto {
    private DocumentDto document;
    private double relevanceScore;
    private double trustScore;
    private double confidenceScore;
    private String snippet;
    private String aiExplanation;
    private List<String> relatedDocIds;
    private Map<String, String> highlights;
}
