package com.searchengine.grpc;

import com.searchengine.grpc.searchengine.*;
import com.searchengine.service.SearchService;
import io.grpc.stub.StreamObserver;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

@Component
public class SearchServiceImpl extends SearchServiceGrpc.SearchServiceImplBase {
    
    @Autowired
    private SearchService searchService;
    
    @Override
    public void search(SearchRequest request, StreamObserver<SearchResponse> responseObserver) {
        try {
            // Convert gRPC request to service request
            com.searchengine.dto.SearchRequestDto dto = new com.searchengine.dto.SearchRequestDto();
            dto.setQuery(request.getQuery());
            dto.setPage(request.getPage());
            dto.setPageSize(request.getPageSize());
            
            // Call service
            com.searchengine.dto.SearchResultPageDto result = searchService.search(dto);
            
            // Convert to gRPC response
            SearchResponse response = SearchResponse.newBuilder()
                .addAllResults(result.getResults().stream()
                    .map(this::convertSearchResult)
                    .collect(java.util.stream.Collectors.toList()))
                .setTotalCount(result.getTotalCount())
                .setPage(result.getPage())
                .setPageSize(result.getPageSize())
                .setRequestId(request.getRequestId())
                .setQueryTimeMs(result.getQueryTimeMs())
                .build();
            
            responseObserver.onNext(response);
            responseObserver.onCompleted();
        } catch (Exception e) {
            responseObserver.onError(io.grpc.Status.INTERNAL
                .withDescription(e.getMessage())
                .asRuntimeException());
        }
    }
    
    @Override
    public void semanticSearch(SearchRequest request, StreamObserver<SearchResponse> responseObserver) {
        // For now, call regular search with semantic mode
        search(request, responseObserver);
    }
    
    private SearchResult convertSearchResult(com.searchengine.dto.SearchResultDto dto) {
        return SearchResult.newBuilder()
            .setDocument(convertDocumentMetadata(dto.getDocument()))
            .setRelevanceScore(dto.getRelevanceScore())
            .setTrustScore(dto.getTrustScore())
            .setConfidenceScore(dto.getConfidenceScore())
            .setSnippet(dto.getSnippet())
            .setAiExplanation(dto.getAiExplanation())
            .addAllRelatedDocIds(dto.getRelatedDocIds())
            .putAllHighlights(dto.getHighlights())
            .build();
    }
    
    private DocumentMetadata convertDocumentMetadata(com.searchengine.model.DocumentMetadata metadata) {
        DocumentMetadata.Builder builder = DocumentMetadata.newBuilder()
            .setId(metadata.getId())
            .setTitle(metadata.getTitle())
            .addAllAuthors(metadata.getAuthors())
            .setSource(metadata.getSource())
            .setSourceTypeUrl(metadata.getSourceUrl())
            .setDomain(metadata.getDomain())
            .setLanguage(metadata.getLanguage())
            .setFileType(metadata.getFileType())
            .setCreatedAt(metadata.getCreatedAt())
            .setUpdatedAt(metadata.getUpdatedAt())
            .setPublishedAt(metadata.getPublishedAt())
            .putAllTags(metadata.getTags())
            .putAllExtra(metadata.getExtra())
            .setTrustScore(metadata.getTrustScore())
            .setAbstractText(metadata.getAbstractText())
            .addAllReferences(metadata.getReferences());
        
        // Convert enum
        if (metadata.getDocType() != null) {
            builder.setDocType(convertDocType(metadata.getDocType()));
        }
        
        if (metadata.getStatus() != null) {
            builder.setStatus(convertDocumentStatus(metadata.getStatus()));
        }
        
        return builder.build();
    }
    
    private DocumentType convertDocType(String docType) {
        if (docType == null) return DocumentType.DOCUMENT_TYPE_UNSPECIFIED;
        switch (docType.toUpperCase()) {
            case "RESEARCH_PAPER": return DocumentType.DOCUMENT_TYPE_RESEARCH_PAPER;
            case "BOOK": return DocumentType.DOCUMENT_TYPE_BOOK;
            case "REPORT": return DocumentType.DOCUMENT_TYPE_REPORT;
            case "ARTICLE": return DocumentType.DOCUMENT_TYPE_ARTICLE;
            case "CODE": return DocumentType.DOCUMENT_TYPE_CODE;
            case "MANUAL": return DocumentType.DOCUMENT_TYPE_MANUAL;
            case "LEGAL": return DocumentType.DOCUMENT_TYPE_LEGAL;
            case "NOTE": return DocumentType.DOCUMENT_TYPE_NOTE;
            case "THESIS": return DocumentType.DOCUMENT_TYPE_THESIS;
            default: return DocumentType.DOCUMENT_TYPE_UNSPECIFIED;
        }
    }
    
    private DocumentStatus convertDocumentStatus(String status) {
        if (status == null) return DocumentStatus.DOCUMENT_STATUS_UNSPECIFIED;
        switch (status.toUpperCase()) {
            case "ACTIVE": return DocumentStatus.DOCUMENT_STATUS_ACTIVE;
            case "ARCHIVED": return DocumentStatus.DOCUMENT_STATUS_ARCHIVED;
            case "DRAFT": return DocumentStatus.DOCUMENT_STATUS_DRAFT;
            case "RETRACTED": return DocumentStatus.DOCUMENT_STATUS_RETRACTED;
            default: return DocumentStatus.DOCUMENT_STATUS_UNSPECIFIED;
        }
    }
}