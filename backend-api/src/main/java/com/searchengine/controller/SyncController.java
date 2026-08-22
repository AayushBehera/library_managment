package com.searchengine.controller;

import com.searchengine.dto.DocumentSyncDto;
import com.searchengine.service.IngestionService;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

/**
 * Internal endpoint for the AI pipeline to register corpus documents
 * (seed dataset) that were already processed on the pipeline side.
 */
@RestController
@RequestMapping("/internal/documents")
public class SyncController {

    private final IngestionService ingestionService;

    public SyncController(IngestionService ingestionService) {
        this.ingestionService = ingestionService;
    }

    @PostMapping("/sync")
    public Map<String, Integer> sync(@RequestBody List<DocumentSyncDto> documents) {
        return ingestionService.syncDocuments(documents);
    }
}
