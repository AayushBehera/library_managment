package com.searchengine.dto;

import lombok.Builder;
import lombok.Data;

import java.util.Map;

@Data
@Builder
public class HealthDto {
    private String status;
    private String version;
    private long uptimeSeconds;
    private Map<String, String> dependencies;
}
