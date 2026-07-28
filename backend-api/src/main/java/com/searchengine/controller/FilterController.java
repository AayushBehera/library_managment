package com.searchengine.controller;

import com.searchengine.dto.FilterOptionsDto;
import com.searchengine.service.FilterService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/filters")
public class FilterController {

    private final FilterService filterService;

    public FilterController(FilterService filterService) {
        this.filterService = filterService;
    }

    @GetMapping
    public ResponseEntity<FilterOptionsDto> getFilters() {
        return ResponseEntity.ok(filterService.getFilterOptions());
    }
}
