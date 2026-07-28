package com.searchengine.controller;

import com.searchengine.dto.IngestRequestDto;
import com.searchengine.dto.IngestResultDto;
import com.searchengine.dto.VerifyRequestDto;
import com.searchengine.dto.VerificationDto;
import com.searchengine.service.DocumentService;
import com.searchengine.service.IngestionService;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
public class IngestController {

    private final IngestionService ingestionService;
    private final DocumentService documentService;

    public IngestController(IngestionService ingestionService, DocumentService documentService) {
        this.ingestionService = ingestionService;
        this.documentService = documentService;
    }

    @PostMapping("/ingest")
    public ResponseEntity<IngestResultDto> ingest(
            @Valid @RequestBody IngestRequestDto request) {
        IngestResultDto response = ingestionService.ingest(request);
        return ResponseEntity.ok(response);
    }

    @PostMapping("/verify")
    public ResponseEntity<VerificationDto> verify(
            @Valid @RequestBody VerifyRequestDto request) {
        return ResponseEntity.ok(documentService.verifyDocument(request.getDocumentId()));
    }
}
