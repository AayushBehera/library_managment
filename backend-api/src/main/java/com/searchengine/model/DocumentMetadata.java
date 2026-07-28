package com.searchengine.model;

import lombok.Builder;
import lombok.Data;

import java.util.List;
import java.util.Map;

@Data
@Builder
public class DocumentMetadata {

    private String id;
    private String title;
    private List<String> authors;
    private String source;
    private String sourceUrl;
    private String docType;
    private String domain;
    private String language;
    private String fileType;
    private long createdAt;
    private long updatedAt;
    private long publishedAt;
    private Map<String, String> tags;
    private String status;
    private double trustScore;
    private String abstractText;
    private List<String> references;
}
