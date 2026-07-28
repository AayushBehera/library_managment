package com.searchengine.grpc;

import com.searchengine.grpc.searchengine.*;
import io.grpc.stub.StreamObserver;
import org.springframework.stereotype.Component;

@Component
public class HealthServiceImpl extends HealthServiceGrpc.HealthServiceImplBase {
    
    @Override
    public void checkHealth(HealthCheckRequest request, StreamObserver<HealthCheckResponse> responseObserver) {
        HealthCheckResponse response = HealthCheckResponse.newBuilder()
            .setStatus(HealthCheckResponse.ServingStatus.SERVING)
            .setTimestamp(System.currentTimeMillis())
            .build();
        
        responseObserver.onNext(response);
        responseObserver.onCompleted();
    }
    
    @Override
    public void checkDocumentHealth(CheckDocumentHealthRequest request, StreamObserver<CheckDocumentHealthResponse> responseObserver) {
        CheckDocumentHealthResponse response = CheckDocumentHealthResponse.newBuilder()
            .setStatus(CheckDocumentHealthResponse.HealthStatus.HEALTHY)
            .setDatabaseStatus(CheckDocumentHealthResponse.DatabaseStatus.ONLINE)
            .setRedisStatus(CheckDocumentHealthResponse.RedisStatus.ONLINE)
            .setAiPipelineStatus(CheckDocumentHealthResponse.AiPipelineStatus.ONLINE)
            .build();
        
        responseObserver.onNext(response);
        responseObserver.onCompleted();
    }
}