package com.searchengine.config;

import java.util.concurrent.TimeUnit;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import io.grpc.ManagedChannel;
import io.grpc.ManagedChannelBuilder;

@Configuration
public class GrpcClientConfig {

    @Value("${core-engine.url:localhost:50051}")
    private String coreEngineUrl;

    @Value("${core-engine.timeout:30}")
    private int timeoutSeconds;

    @Bean
    public ManagedChannel coreEngineChannel() {
        String host = coreEngineUrl.contains("://")
            ? coreEngineUrl.split("://")[1].split(":")[0]
            : coreEngineUrl.split(":")[0];
        String[] hostParts = coreEngineUrl.split(":");
        int port = coreEngineUrl.contains(":")
            ? Integer.parseInt(hostParts[hostParts.length - 1])
            : 50051;

        return ManagedChannelBuilder
            .forAddress(host, port)
            .usePlaintext()
            .keepAliveTime(timeoutSeconds, TimeUnit.SECONDS)
            .maxInboundMessageSize(16 * 1024 * 1024)
            .build();
    }
}
