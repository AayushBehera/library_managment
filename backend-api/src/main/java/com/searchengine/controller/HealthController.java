package com.searchengine.controller;

import com.searchengine.dto.HealthDto;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

import java.time.Instant;
import java.util.Map;

@RestController
public class HealthController {

    private final Instant startTime = Instant.now();

    @Value("${app.version:1.0.0}")
    private String version;

    @GetMapping("/health")
    public ResponseEntity<HealthDto> health() {
        long uptimeSeconds = Instant.now().getEpochSecond() - startTime.getEpochSecond();

        return ResponseEntity.ok(HealthDto.builder()
            .status("healthy")
            .version(version)
            .uptimeSeconds(uptimeSeconds)
            .dependencies(Map.of(
                "ai-pipeline", "http://localhost:8001",
                "core-engine", "localhost:50051",
                "redis", "localhost:6379",
                "postgres", "localhost:5432"
            ))
            .build());
    }
}
