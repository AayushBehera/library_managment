package com.searchengine.service;

import com.searchengine.dto.*;
import com.searchengine.entity.DocumentEntity;
import com.searchengine.exception.ResourceNotFoundException;
import com.searchengine.mapper.DocumentMapper;
import com.searchengine.repository.DocumentChunkRepository;
import com.searchengine.repository.DocumentRepository;
import jakarta.annotation.PostConstruct;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;
import org.springframework.core.ParameterizedTypeReference;
import org.springframework.web.reactive.function.client.WebClient;

import java.time.Duration;
import java.util.*;

@Service
public class DocumentService {

    private static final Logger log = LoggerFactory.getLogger(DocumentService.class);

    private final DocumentRepository documentRepository;
    private final DocumentChunkRepository chunkRepository;
    private WebClient aiPipelineClient;

    @Value("${ai-pipeline.url:http://localhost:8001}")
    private String aiPipelineUrl;

    public DocumentService(
            DocumentRepository documentRepository,
            DocumentChunkRepository chunkRepository) {
        this.documentRepository = documentRepository;
        this.chunkRepository = chunkRepository;
    }

    @PostConstruct
    public void init() {
        this.aiPipelineClient = WebClient.builder()
            .baseUrl(aiPipelineUrl)
            .defaultHeader("Content-Type", "application/json")
            .build();
    }

    public DocumentDetailDto getDocumentDetail(String documentId) {
        DocumentEntity doc = documentRepository.findById(documentId)
            .orElseThrow(() -> new ResourceNotFoundException("Document", documentId));

        var chunks = chunkRepository.findByDocumentIdOrderByChunkIndex(documentId);

        return DocumentDetailDto.builder()
            .document(DocumentMapper.toDto(doc))
            .chunks(chunks.stream().map(DocumentMapper::toChunkDto).toList())
            .relatedDocuments(List.of())
            .build();
    }

    public DocumentDto getDocument(String documentId) {
        DocumentEntity doc = documentRepository.findById(documentId)
            .orElseThrow(() -> new ResourceNotFoundException("Document", documentId));
        return DocumentMapper.toDto(doc);
    }

    public SummaryDto getSummary(String documentId, int maxLength) {
        documentRepository.findById(documentId)
            .orElseThrow(() -> new ResourceNotFoundException("Document", documentId));

        try {
            Map<String, Object> result = aiPipelineClient.get()
                .uri("/document/{id}/summary?max_length={maxLength}", documentId, maxLength)
                .retrieve()
                .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {})
                .block(Duration.ofSeconds(20));

            if (result != null) {
                @SuppressWarnings("unchecked")
                List<String> keyPoints = (List<String>) result.getOrDefault("key_points", List.of());
                Number confidence = (Number) result.getOrDefault("confidence", 0.0);

                return SummaryDto.builder()
                    .summary((String) result.getOrDefault("summary", ""))
                    .keyPoints(keyPoints)
                    .confidence(confidence.doubleValue())
                    .build();
            }
        } catch (Exception e) {
            log.warn("AI pipeline summary failed for {}: {}", documentId, e.getMessage());
        }

        // Fallback: generate basic summary from document content
        var chunks = chunkRepository.findByDocumentIdOrderByChunkIndex(documentId);
        String content = chunks.stream()
            .map(c -> c.getContent())
            .reduce("", (a, b) -> a + " " + b);

        String summary = content.length() > maxLength
            ? content.substring(0, maxLength) + "..."
            : content;

        return SummaryDto.builder()
            .summary(summary)
            .keyPoints(List.of())
            .confidence(0.5)
            .build();
    }

    public VerificationDto verifyDocument(String documentId) {
        DocumentEntity doc = documentRepository.findById(documentId)
            .orElseThrow(() -> new ResourceNotFoundException("Document", documentId));

        List<String> flags = new ArrayList<>();

        if (doc.getTrustScore() < 0.3) {
            flags.add("Low trust score");
        }
        if (doc.getAuthors() == null || doc.getAuthors().isEmpty()) {
            flags.add("No authors listed");
        }
        if (doc.getSource() == null || doc.getSource().isBlank()) {
            flags.add("No source attribution");
        }
        if (doc.getAbstractText() == null || doc.getAbstractText().isBlank()) {
            flags.add("No abstract available");
        }

        boolean verified = flags.isEmpty() && doc.getTrustScore() > 0.5;

        return VerificationDto.builder()
            .verified(verified)
            .trustScore(doc.getTrustScore())
            .flags(flags)
            .duplicateIds(List.of())
            .verificationNotes(verified
                ? "Document passes all credibility checks."
                : "Document has " + flags.size() + " credibility concern(s).")
            .build();
    }

    public List<DocumentDto> getRelated(String documentId, int limit) {
        DocumentEntity doc = documentRepository.findById(documentId)
            .orElseThrow(() -> new ResourceNotFoundException("Document", documentId));

        return documentRepository
            .findByDomain(doc.getDomain(), PageRequest.of(0, limit + 1))
            .getContent().stream()
            .filter(d -> !d.getId().equals(documentId))
            .limit(limit)
            .map(DocumentMapper::toDto)
            .toList();
    }

    public Page<DocumentEntity> search(String query, String domain, String docType,
                                        String language, Double minTrust, int page, int size) {
        return documentRepository.searchDocuments(
            query, domain, docType, language, minTrust,
            PageRequest.of(page, size, Sort.by(Sort.Direction.DESC, "trustScore"))
        );
    }
}
