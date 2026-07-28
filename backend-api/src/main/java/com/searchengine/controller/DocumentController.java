package com.searchengine.controller;

import com.searchengine.dto.DocumentDetailDto;
import com.searchengine.dto.DocumentDto;
import com.searchengine.dto.SummaryDto;
import com.searchengine.service.DocumentService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/document")
public class DocumentController {

    private final DocumentService documentService;

    public DocumentController(DocumentService documentService) {
        this.documentService = documentService;
    }

    @GetMapping("/{id}")
    public ResponseEntity<DocumentDetailDto> getDocument(@PathVariable String id) {
        return ResponseEntity.ok(documentService.getDocumentDetail(id));
    }

    @GetMapping("/{id}/related")
    public ResponseEntity<Map<String, List<DocumentDto>>> getRelated(
            @PathVariable String id,
            @RequestParam(defaultValue = "5") int limit) {
        var related = documentService.getRelated(id, limit);
        return ResponseEntity.ok(Map.of("related", related));
    }

    @GetMapping("/{id}/summary")
    public ResponseEntity<SummaryDto> getSummary(
            @PathVariable String id,
            @RequestParam(defaultValue = "200") int maxLength) {
        return ResponseEntity.ok(documentService.getSummary(id, maxLength));
    }
}
