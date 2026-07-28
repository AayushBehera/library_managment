package com.searchengine.grpc;

import com.searchengine.grpc.searchengine.*;
import com.searchengine.service.IngestionService;
import io.grpc.stub.StreamObserver;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

@Component
public class IngestionServiceImpl extends IngestionServiceGrpc.IngestionServiceImplBase {
    
    @Autowired
    private IngestionService ingestionService;
    
    @Override
    public void ingest(IngestRequest request, StreamObserver<IngestResponse> responseObserver) {
        try {
            com.searchengine.dto.IngestRequestDto dto = new com.searchengine.dto.IngestRequestDto();
            dto.setDocumentId(request.getDocumentId());
            dto.setContent(request.getContent().toStringUtf8());
            dto.setFilename(request.getFilename());
            dto.setMimeType(request.getMimeType());
            dto.setMetadata(request.getMetadataMap());
            dto.setGenerateEmbeddings(request.getGenerateEmbeddings());
            
            com.searchengine.dto.IngestResultDto result = ingestionService.ingestDocument(dto);
            
            IngestResponse response = IngestResponse.newBuilder()
                .setDocumentId(result.getDocumentId())
                .setSuccess(result.isSuccess())
                .setMessage(result.getMessage())
                .setChunksCreated(result.getChunksCreated())
                .setMetadata(convertDocumentMetadata(result.getMetadata()))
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
    public void verify(VerifyRequest request, StreamObserver<VerifyResponse> responseObserver) {
        try {
            com.searchengine.dto.VerifyRequestDto dto = new com.searchengine.dto.VerifyRequestDto();
            dto.setDocumentId(request.getDocumentId());
            dto.setSourceUrl(request.getSourceUrl());
            dto.setCheckCitations(request.getCheckCitations());
            dto.setCheckDuplicates(request.getCheckDuplicates());
            
            com.searchengine.dto.VerificationDto result = ingestionService.verifyDocument(dto);
            
            VerifyResponse response = VerifyResponse.newBuilder()
                .setVerified(result.isVerified())
                .setTrustScore(result.getTrustScore())
                .addAllFlags(result.getFlags())
                .addAllDuplicateIds(result.getDuplicateIds())
                .setVerificationNotes(result.getVerificationNotes())
                .build();
            
            responseObserver.onNext(response);
            responseObserver.onCompleted();
        } catch (Exception e) {
            responseObserver.onError(io.grpc.Status.INTERNAL
                .withDescription(e.getMessage())
                .asRuntimeException());
        }
    }
}