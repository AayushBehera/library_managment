package com.searchengine.mapper;

import com.searchengine.dto.ChunkDto;
import com.searchengine.dto.DocumentDto;
import com.searchengine.entity.DocumentAuthorEntity;
import com.searchengine.entity.DocumentChunkEntity;
import com.searchengine.entity.DocumentEntity;
import com.searchengine.entity.DocumentTagEntity;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

public final class DocumentMapper {

    private DocumentMapper() {}

    public static DocumentDto toDto(DocumentEntity entity) {
        if (entity == null) return null;

        Map<String, String> tags = new HashMap<>();
        if (entity.getTags() != null) {
            for (DocumentTagEntity tag : entity.getTags()) {
                tags.put(tag.getKey(), tag.getValue());
            }
        }

        List<String> authors = entity.getAuthors() != null
            ? entity.getAuthors().stream().map(DocumentAuthorEntity::getName).toList()
            : List.of();

        return DocumentDto.builder()
            .id(entity.getId())
            .title(entity.getTitle())
            .authors(authors)
            .source(entity.getSource())
            .sourceUrl(entity.getSourceUrl())
            .docType(entity.getDocType())
            .domain(entity.getDomain())
            .language(entity.getLanguage())
            .fileType(entity.getFileType())
            .createdAt(entity.getCreatedAt() != null ? entity.getCreatedAt().getEpochSecond() : 0)
            .updatedAt(entity.getUpdatedAt() != null ? entity.getUpdatedAt().getEpochSecond() : 0)
            .publishedAt(entity.getPublishedAt() != null ? entity.getPublishedAt().getEpochSecond() : 0)
            .tags(tags)
            .status(entity.getStatus())
            .trustScore(entity.getTrustScore())
            .abstractText(entity.getAbstractText())
            .chunkCount(entity.getChunks() != null ? entity.getChunks().size() : 0)
            .build();
    }

    public static ChunkDto toChunkDto(DocumentChunkEntity entity) {
        if (entity == null) return null;
        return ChunkDto.builder()
            .id(entity.getId())
            .documentId(entity.getDocument() != null ? entity.getDocument().getId() : null)
            .chunkIndex(entity.getChunkIndex())
            .content(entity.getContent())
            .build();
    }

    public static DocumentEntity toEntity(DocumentDto dto) {
        if (dto == null) return null;

        DocumentEntity entity = new DocumentEntity();
        entity.setId(dto.getId());
        entity.setTitle(dto.getTitle());
        entity.setSource(dto.getSource());
        entity.setSourceUrl(dto.getSourceUrl());
        entity.setDocType(dto.getDocType());
        entity.setDomain(dto.getDomain());
        entity.setLanguage(dto.getLanguage());
        entity.setFileType(dto.getFileType());
        entity.setTrustScore(dto.getTrustScore());
        entity.setAbstractText(dto.getAbstractText());
        entity.setStatus(dto.getStatus() != null ? dto.getStatus() : "ACTIVE");
        return entity;
    }
}
