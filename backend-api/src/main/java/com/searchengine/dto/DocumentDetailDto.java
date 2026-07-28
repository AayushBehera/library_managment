package com.searchengine.dto;

import lombok.Builder;
import lombok.Data;

import java.util.List;

@Data
@Builder
public class DocumentDetailDto {
    private DocumentDto document;
    private List<ChunkDto> chunks;
    private List<DocumentDto> relatedDocuments;
}
