package com.searchengine.dto;

import lombok.Builder;
import lombok.Data;

import java.util.List;

@Data
@Builder
public class FilterOptionsDto {
    private List<FilterOption> domains;
    private List<FilterOption> docTypes;
    private List<FilterOption> languages;
    private List<FilterOption> fileTypes;
    private List<FilterOption> years;

    @Data
    @Builder
    public static class FilterOption {
        private String value;
        private int count;
    }
}
