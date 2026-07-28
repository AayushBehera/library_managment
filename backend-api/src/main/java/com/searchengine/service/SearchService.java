package com.searchengine.service;

import java.time.Duration;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

import jakarta.annotation.PostConstruct;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;
import org.springframework.web.reactive.function.client.WebClient;

import com.searchengine.dto.DocumentDto;
import com.searchengine.dto.SearchRequestDto;
import com.searchengine.dto.SearchResultDto;
import com.searchengine.dto.SearchResultPageDto;
import com.searchengine.entity.DocumentEntity;
import com.searchengine.mapper.DocumentMapper;
import com.searchengine.repository.DocumentRepository;

@Service
public class SearchService {

    private static final Logger log = LoggerFactory.getLogger(SearchService.class);

    private final DocumentRepository documentRepository;
    private WebClient aiPipelineClient;

    @Value("${ai-pipeline.url:http://localhost:8001}")
    private String aiPipelineUrl;

    public SearchService(DocumentRepository documentRepository) {
        this.documentRepository = documentRepository;
    }

    @PostConstruct
    public void init() {
        this.aiPipelineClient = WebClient.builder()
            .baseUrl(aiPipelineUrl)
            .defaultHeader("Content-Type", "application/json")
            .build();
    }

    public SearchResultPageDto search(SearchRequestDto request) {
        long startTime = System.currentTimeMillis();

        // Try AI pipeline first for semantic/hybrid search
        if ("semantic".equals(request.getMode()) || "hybrid".equals(request.getMode())) {
            try {
                return aiSearch(request, startTime);
            } catch (Exception e) {
                log.warn("AI search failed, falling back to DB: {}", e.getMessage());
            }
        }

        // Fallback: database text search
        return dbSearch(request, startTime);
    }

    private SearchResultPageDto aiSearch(SearchRequestDto request, long startTime) {
        Map<String, Object> body = new HashMap<>();
        body.put("query", request.getQuery());
        body.put("mode", request.getMode());
        body.put("page", request.getPage());
        body.put("page_size", request.getPageSize());

        if (request.getFilters() != null) {
            body.put("filters", request.getFilters());
        }

        @SuppressWarnings("unchecked")
        Map<String, Object> result = aiPipelineClient.post()
            .uri("/search")
            .bodyValue(body)
            .retrieve()
            .bodyToMono(Map.class)
            .block(Duration.ofSeconds(30));

        if (result == null) {
            return emptyResponse(request, startTime);
        }

        return mapAiResponse(result, request, startTime);
    }

    private SearchResultPageDto dbSearch(SearchRequestDto request, long startTime) {
        String domain = null, docType = null, language = null;
        Double minTrust = null;

        if (request.getFilters() != null) {
            var f = request.getFilters();
            if (f.getDomains() != null && !f.getDomains().isEmpty()) domain = f.getDomains().get(0);
            if (f.getDocTypes() != null && !f.getDocTypes().isEmpty()) docType = f.getDocTypes().get(0);
            if (f.getLanguages() != null && !f.getLanguages().isEmpty()) language = f.getLanguages().get(0);
            minTrust = f.getMinTrustScore();
        }

        Page<DocumentEntity> page = documentRepository.searchDocuments(
            request.getQuery(), domain, docType, language, minTrust,
            PageRequest.of(request.getPage() - 1, request.getPageSize(),
                Sort.by(Sort.Direction.DESC, "trustScore"))
        );

        List<SearchResultDto> results = page.getContent().stream()
            .map(doc -> SearchResultDto.builder()
                .document(DocumentMapper.toDto(doc))
                .relevanceScore(doc.getTrustScore())
                .trustScore(doc.getTrustScore())
                .confidenceScore(doc.getTrustScore() * 0.9)
                .snippet(getSafeSnippet(doc.getAbstractText()))
                .aiExplanation("Matched via text search on title and metadata.")
                .relatedDocIds(List.of())
                .highlights(Map.of())
                .build())
            .toList();

        double elapsed = System.currentTimeMillis() - startTime;

        return SearchResultPageDto.builder()
            .results(results)
            .totalCount((int) page.getTotalElements())
            .page(request.getPage())
            .pageSize(request.getPageSize())
            .queryId(UUID.randomUUID().toString())
            .queryTimeMs(elapsed)
            .suggestedQueries(List.of())
            .facetCounts(Map.of())
            .build();
    }

    private String getSafeSnippet(String abstractText) {
        if (abstractText == null || abstractText.isEmpty()) {
            return "";
        }
        return abstractText.substring(0, Math.min(200, abstractText.length()));
    }

    private SearchResultPageDto mapAiResponse(
            Map<String, Object> result, SearchRequestDto request, long startTime) {

        List<SearchResultDto> results = new ArrayList<>();

        @SuppressWarnings("unchecked")
        List<Map<String, Object>> rawResults = (List<Map<String, Object>>) result.get("results");
        if (rawResults != null) {
            for (Map<String, Object> raw : rawResults) {
                @SuppressWarnings("unchecked")
                Map<String, Object> docMap = (Map<String, Object>) raw.get("document");

                DocumentDto docDto = DocumentDto.builder()
                    .id((String) docMap.get("id"))
                    .title((String) docMap.get("title"))
                    .authors(docMap.containsKey("authors")
                        ? getAuthors(docMap)
                        : List.of())
                    .docType((String) docMap.get("doc_type"))
                    .domain((String) docMap.get("domain"))
                    .language((String) docMap.getOrDefault("language", "en"))
                    .trustScore(toDouble(raw.get("trust_score")))
                    .build();

                results.add(SearchResultDto.builder()
                    .document(docDto)
                    .relevanceScore(toDouble(raw.get("relevance_score")))
                    .trustScore(toDouble(raw.get("trust_score")))
                    .confidenceScore(toDouble(raw.get("confidence_score")))
                    .snippet((String) raw.getOrDefault("snippet", ""))
                    .aiExplanation((String) raw.getOrDefault("ai_explanation", ""))
                    .relatedDocIds(List.of())
                    .highlights(Map.of())
                    .build());
            }
        }

        double elapsed = System.currentTimeMillis() - startTime;

        return SearchResultPageDto.builder()
            .results(results)
            .totalCount(toInt(result.get("total_count")))
            .page(request.getPage())
            .pageSize(request.getPageSize())
            .queryId((String) result.getOrDefault("query_id", UUID.randomUUID().toString()))
            .queryTimeMs(elapsed)
            .suggestedQueries(List.of())
            .facetCounts(Map.of())
            .build();
    }

    private SearchResultPageDto emptyResponse(SearchRequestDto request, long startTime) {
        return SearchResultPageDto.builder()
            .results(List.of())
            .totalCount(0)
            .page(request.getPage())
            .pageSize(request.getPageSize())
            .queryId(UUID.randomUUID().toString())
            .queryTimeMs(System.currentTimeMillis() - startTime)
            .suggestedQueries(List.of())
            .facetCounts(Map.of())
            .build();
    }

    @SuppressWarnings("unchecked")
    private List<String> getAuthors(Map<String, Object> docMap) {
        List<Object> authors = (List<Object>) docMap.get("authors");
        return authors != null ? authors.stream().map(Object::toString).toList() : List.of();
    }

    private double toDouble(Object val) {
        if (val == null) {
            return 0.0;
        }
        return val instanceof Number ? ((Number) val).doubleValue() : 0.0;
    }

    private int toInt(Object val) {
        if (val == null) {
            return 0;
        }
        return val instanceof Number ? ((Number) val).intValue() : 0;
    }
}
