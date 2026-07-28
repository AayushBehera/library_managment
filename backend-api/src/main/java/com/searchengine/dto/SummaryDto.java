package com.searchengine.dto;

import lombok.Builder;
import lombok.Data;

import java.util.List;

@Data
@Builder
public class SummaryDto {
    private String summary;
    private List<String> keyPoints;
    private double confidence;
}
