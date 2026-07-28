package com.searchengine.grpc;

import io.grpc.Server;
import io.grpc.ServerBuilder;
import jakarta.annotation.PostConstruct;
import jakarta.annotation.PreDestroy;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

import java.io.IOException;

@Component
public class GrpcServer {
    private static final Logger logger = LoggerFactory.getLogger(GrpcServer.class);
    
    private Server server;
    
    @Value("${grpc.server.port:50052}")
    private int port;
    
    private final SearchServiceImpl searchService;
    private final DocumentServiceImpl documentService;
    private final IngestionServiceImpl ingestionService;
    private final FilterServiceImpl filterService;
    private final HealthServiceImpl healthService;

    public GrpcServer(SearchServiceImpl searchService, DocumentServiceImpl documentService, IngestionServiceImpl ingestionService, FilterServiceImpl filterService, HealthServiceImpl healthService) {
        this.searchService = searchService;
        this.documentService = documentService;
        this.ingestionService = ingestionService;
        this.filterService = filterService;
        this.healthService = healthService;
    }

    @PostConstruct
    public void start() throws IOException {
        server = ServerBuilder.forPort(port)
            .addService(searchService)
            .addService(documentService)
            .addService(ingestionService)
            .addService(filterService)
            .addService(healthService)
            .build()
            .start();
        
        logger.info("gRPC Server started on port {}", port);
        
        Runtime.getRuntime().addShutdownHook(new Thread(() -> {
            logger.info("Shutting down gRPC server...");
            GrpcServer.this.stop();
            logger.info("gRPC server stopped.");
        }));
    }
    
    private void stop() {
        if (server != null) {
            server.shutdown();
        }
    }
    
    public void blockUntilShutdown() throws InterruptedException {
        if (server != null) {
            server.awaitTermination();
        }
    }
    
    @PreDestroy
    public void destroy() {
        stop();
    }
}