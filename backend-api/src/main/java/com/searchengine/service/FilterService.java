package com.searchengine.service;

import com.searchengine.dto.FilterOptionsDto;
import com.searchengine.repository.DocumentRepository;
import org.springframework.stereotype.Service;

import java.util.ArrayList;
import java.util.List;

@Service
public class FilterService {

    private final DocumentRepository documentRepository;

    public FilterService(DocumentRepository documentRepository) {
        this.documentRepository = documentRepository;
    }

    public FilterOptionsDto getFilterOptions() {
        List<FilterOptionsDto.FilterOption> domains = new ArrayList<>();
        for (Object[] row : documentRepository.countByDomain()) {
            domains.add(FilterOptionsDto.FilterOption.builder()
                .value((String) row[0])
                .count(((Long) row[1]).intValue())
                .build());
        }

        List<FilterOptionsDto.FilterOption> docTypes = new ArrayList<>();
        for (Object[] row : documentRepository.countByDocType()) {
            docTypes.add(FilterOptionsDto.FilterOption.builder()
                .value((String) row[0])
                .count(((Long) row[1]).intValue())
                .build());
        }

        List<FilterOptionsDto.FilterOption> languages = new ArrayList<>();
        for (Object[] row : documentRepository.countByLanguage()) {
            languages.add(FilterOptionsDto.FilterOption.builder()
                .value((String) row[0])
                .count(((Long) row[1]).intValue())
                .build());
        }

        return FilterOptionsDto.builder()
            .domains(domains)
            .docTypes(docTypes)
            .languages(languages)
            .fileTypes(List.of())
            .years(List.of())
            .build();
    }
}
