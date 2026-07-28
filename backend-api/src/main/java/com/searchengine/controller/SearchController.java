package com.searchengine.controller;

import com.searchengine.dto.SearchRequestDto;
import com.searchengine.dto.SearchResultPageDto;
import com.searchengine.service.SearchService;
import jakarta.validation.Valid;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping
public class SearchController {

    private final SearchService searchService;

    public SearchController(SearchService searchService) {
        this.searchService = searchService;
    }

    @PostMapping("/search")
    public ResponseEntity<SearchResultPageDto> search(
            @Valid @RequestBody SearchRequestDto request) {
        SearchResultPageDto response = searchService.search(request);
        return ResponseEntity.ok(response);
    }

    @PostMapping("/semantic-search")
    public ResponseEntity<SearchResultPageDto> semanticSearch(
            @Valid @RequestBody SearchRequestDto request) {
        request.setMode("semantic");
        SearchResultPageDto response = searchService.search(request);
        return ResponseEntity.ok(response);
    }
}
