package com.searchengine.dto;

import lombok.Builder;
import lombok.Data;

import java.util.List;

@Data
@Builder
public class VerificationDto {
    private boolean verified;
    private double trustScore;
    private List<String> flags;
    private List<String> duplicateIds;
    private String verificationNotes;
}
