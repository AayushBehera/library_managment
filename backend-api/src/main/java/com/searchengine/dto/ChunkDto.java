package com.searchengine.dto;

import lombok.Builder;
import lombok.Data;

@Data
@Builder
public class ChunkDto {
    private String id;
    private String documentId;
    private int chunkIndex;
    private String content;
}
