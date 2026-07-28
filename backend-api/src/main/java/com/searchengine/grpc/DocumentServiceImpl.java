package com.searchengine.grpc;

import com.searchengine.grpc.searchengine.*;
import com.searchengine.service.DocumentService;
import io.grpc.stub.StreamObserver;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

@Component
public class DocumentServiceImpl extends DocumentServiceGrpc.DocumentServiceImplBase {
    
    @Autowired
    private DocumentService documentService;
    
    @Override
    public void getDocument(GetDocumentRequest request, StreamObserver<GetDocumentResponse> responseObserver) {
        try {
            String docId = request.getDocumentId();
            com.searchengine.dto.DocumentDetailDto dto = documentService.getDocumentById(docId);
            
            GetDocumentResponse response = GetDocumentResponse.newBuilder()
                .setDocument(convertDocumentMetadata(dto.getDocument()))
                .addAllChunks(dto.getChunks().stream()
                    .map(this::convertDocumentChunk)
                    .collect(java.util.stream.Collectors.toList()))
                .addAllRelatedDocuments(dto.getRelatedDocuments().stream()
                    .map(this::convertDocumentMetadata)
                    .collect(java.util.stream.Collectors.toList()))
                .build();
            
            responseObserver.onNext(response);
            responseObserver.onCompleted();
        } catch (Exception e) {
            responseObserver.onError(io.grpc.Status.NOT_FOUND
                .withDescription("Document not found: " + e.getMessage())
                .asRuntimeException());
        }
    }
    
    @Override
    public void getRelated(GetRelatedRequest request, StreamObserver<GetRelatedResponse> responseObserver) {
        try {
            String docId = request.getDocumentId();
            int limit = request.getLimit();
            
            com.searchengine.dto.SearchResultPageDto result = documentService.getRelatedDocuments(docId, limit);
            
            GetRelatedResponse response = GetRelatedResponse.newBuilder()
                .addAllRelated(result.getResults().stream()
                    .map(this::convertSearchResult)
                    .collect(java.util.stream.Collectors.toList()))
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
    public void getSummary(GetSummaryRequest request, StreamObserver<GetSummaryResponse> responseObserver) {
        try {
            String docId = request.getDocumentId();
            int maxLength = request.getMaxLength();
            
            com.searchengine.dto.SummaryDto dto = documentService.getDocumentSummary(docId, maxLength);
            
            GetSummaryResponse response = GetSummaryResponse.newBuilder()
                .setSummary(dto.getSummary())
                .addAllKeyPoints(dto.getKeyPoints())
                .setConfidence(dto.getConfidence())
                .build();
            
            responseObserver.onNext(response);
            responseObserver.onCompleted();
        } catch (Exception e) {
            responseObserver.onError(io.grpc.Status.INTERNAL
                .withDescription(e.getMessage())
                .asRuntimeException());
        }
    }
    
    private DocumentChunk convertDocumentChunk(com.searchengine.dto.ChunkDto dto) {
        return DocumentChunk.newBuilder()
            .setId(dto.getId())
            .setDocumentId(dto.getDocumentId())
            .setChunkIndex(dto.getChunkIndex())
            .setContent(dto.getContent())
            .putAllMetadata(dto.getMetadata())
            .build();
    }
}