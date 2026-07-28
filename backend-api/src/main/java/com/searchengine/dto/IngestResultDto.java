package com.searchengine.dto;

import lombok.Builder;
import lombok.Data;

@Data
@Builder
public class IngestResultDto {
    private String documentId;
    private boolean success;
    private String message;
    private int chunksCreated;
}
