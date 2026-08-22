package com.searchengine.dto;

import lombok.Data;

import java.util.Map;

/**
 * Document registration payload used by the AI pipeline to sync
 * already-processed corpus documents into the backend database.
 */
@Data
public class DocumentSyncDto {

    private String id;

    private String filename;

    private String contentType;

    private Map<String, String> metadata;

    private String abstractText;

    private Long textLength;

    private Integer chunksCount;
}
