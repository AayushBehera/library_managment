package com.searchengine.dto;

import jakarta.validation.constraints.NotBlank;
import lombok.Data;

@Data
public class VerifyRequestDto {

    @NotBlank(message = "Document ID is required")
    private String documentId;

    private String sourceUrl;
    private boolean checkCitations = true;
    private boolean checkDuplicates = true;
}
