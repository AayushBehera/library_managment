package com.searchengine.grpc;

import com.searchengine.grpc.searchengine.*;
import com.searchengine.service.FilterService;
import io.grpc.stub.StreamObserver;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Component;

@Component
public class FilterServiceImpl extends FilterServiceGrpc.FilterServiceImplBase {
    
    @Autowired
    private FilterService filterService;
    
    @Override
    public void getFilters(GetFiltersRequest request, StreamObserver<GetFiltersResponse> responseObserver) {
        try {
            String domain = request.getDomain();
            com.searchengine.dto.FilterOptionsDto dto = filterService.getFilters(domain);
            
            GetFiltersResponse response = GetFiltersResponse.newBuilder()
                .addAllDomains(dto.getDomains().stream()
                    .map(this::convertFilterOption)
                    .collect(java.util.stream.Collectors.toList()))
                .addAllDocTypes(dto.getDocTypes().stream()
                    .map(this::convertFilterOption)
                    .collect(java.util.stream.Collectors.toList()))
                .addAllLanguages(dto.getLanguages().stream()
                    .map(this::convertFilterOption)
                    .collect(java.util.stream.Collectors.toList()))
                .addAllFileTypes(dto.getFileTypes().stream()
                    .map(this::convertFilterOption)
                    .collect(java.util.stream.Collectors.toList()))
                .addAllYears(dto.getYears().stream()
                    .map(this::convertFilterOption)
                    .collect(java.util.stream.Collectors.toList()))
                .addAllAuthors(dto.getAuthors().stream()
                    .map(this::convertFilterOption)
                    .collect(java.util.stream.Collectors.toList()))
                .build();
            
            responseObserver.onNext(response);
            responseObserver.onCompleted();
        } catch (Exception e) {
            responseObserver.onError(io.grpc.Status.INTERNAL
                .withDescription(e.getMessage())
                .asRuntimeException());
        }
    }
    
    private FilterOption convertFilterOption(com.searchengine.dto.FilterOptionDto dto) {
        return FilterOption.newBuilder()
            .setValue(dto.getValue())
            .setCount(dto.getCount())
            .build();
    }
}