package com.searchengine.model;

import lombok.Builder;
import lombok.Data;

@Data
@Builder
public class IngestResponse {

    private String documentId;
    private boolean success;
    private String message;
    private int chunksCreated;
}
