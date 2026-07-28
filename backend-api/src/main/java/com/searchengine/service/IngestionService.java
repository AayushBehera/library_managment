package com.searchengine.service;

import com.searchengine.dto.IngestRequestDto;
import com.searchengine.dto.IngestResultDto;
import com.searchengine.entity.DocumentAuthorEntity;
import com.searchengine.entity.DocumentEntity;
import com.searchengine.entity.DocumentTagEntity;
import com.searchengine.repository.DocumentRepository;
import jakarta.annotation.PostConstruct;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.reactive.function.client.WebClient;

import java.time.Duration;
import java.time.Instant;
import java.util.*;

@Service
public class IngestionService {

    private static final Logger log = LoggerFactory.getLogger(IngestionService.class);

    private final DocumentRepository documentRepository;
    private WebClient aiPipelineClient;

    @Value("${ai-pipeline.url:http://localhost:8001}")
    private String aiPipelineUrl;

    public IngestionService(DocumentRepository documentRepository) {
        this.documentRepository = documentRepository;
    }

    @PostConstruct
    public void init() {
        this.aiPipelineClient = WebClient.builder()
            .baseUrl(aiPipelineUrl)
            .defaultHeader("Content-Type", "application/json")
            .build();
    }

    @Transactional
    public IngestResultDto ingest(IngestRequestDto request) {
        String docId = UUID.randomUUID().toString();
        Map<String, String> metadata = request.getMetadata() != null
            ? request.getMetadata()
            : Map.of();

        // Build entity
        DocumentEntity doc = new DocumentEntity();
        doc.setId(docId);
        doc.setTitle(metadata.getOrDefault("title", request.getFilename()));
        doc.setDocType(metadata.getOrDefault("doc_type", "DOCUMENT"));
        doc.setDomain(metadata.getOrDefault("domain", "general"));
        doc.setLanguage(metadata.getOrDefault("language", "en"));
        doc.setFileType(request.getContentType());
        doc.setSource(metadata.getOrDefault("source", "upload"));
        doc.setTrustScore(0.5);
        doc.setStatus("ACTIVE");
        doc.setCreatedAt(Instant.now());
        doc.setUpdatedAt(Instant.now());

        // Parse published_at if provided
        String yearStr = metadata.get("year");
        if (yearStr != null) {
            try {
                int year = Integer.parseInt(yearStr);
                doc.setPublishedAt(Instant.now().minus((2025 - year) * 365L, java.time.temporal.ChronoUnit.DAYS));
            } catch (NumberFormatException ignored) {}
        }

        // Add authors
        String authorStr = metadata.getOrDefault("authors", "Unknown");
        DocumentAuthorEntity authorEntity = new DocumentAuthorEntity();
        authorEntity.setDocument(doc);
        authorEntity.setName(authorStr);
        doc.setAuthors(List.of(authorEntity));

        // Add tags
        List<DocumentTagEntity> tags = new ArrayList<>();
        for (Map.Entry<String, String> entry : metadata.entrySet()) {
            if (!Set.of("title", "authors", "doc_type", "domain", "language", "year", "source").contains(entry.getKey())) {
                DocumentTagEntity tag = new DocumentTagEntity();
                tag.setDocument(doc);
                tag.setKey(entry.getKey());
                tag.setValue(entry.getValue());
                tags.add(tag);
            }
        }
        doc.setTags(tags);

        documentRepository.save(doc);
        log.info("Ingested document {} ({})", docId, doc.getTitle());

        // Call AI pipeline for embedding generation (non-blocking)
        try {
            aiPipelineClient.post()
                .uri("/ingest")
                .bodyValue(Map.of(
                    "document_id", docId,
                    "title", doc.getTitle(),
                    "metadata", metadata
                ))
                .retrieve()
                .bodyToMono(Map.class)
                .timeout(Duration.ofSeconds(10))
                .subscribe(
                    result -> log.info("AI pipeline processed document {}", docId),
                    error -> log.warn("AI pipeline unavailable for {}: {}", docId, error.getMessage())
                );
        } catch (Exception e) {
            log.warn("Could not reach AI pipeline: {}", e.getMessage());
        }

        return IngestResultDto.builder()
            .documentId(docId)
            .success(true)
            .message("Document ingested successfully")
            .chunksCreated(0)
            .build();
    }
}
