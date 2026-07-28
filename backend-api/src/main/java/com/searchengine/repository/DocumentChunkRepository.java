package com.searchengine.repository;

import com.searchengine.entity.DocumentChunkEntity;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface DocumentChunkRepository extends JpaRepository<DocumentChunkEntity, String> {

    List<DocumentChunkEntity> findByDocumentIdOrderByChunkIndex(String documentId);

    long countByDocumentId(String documentId);

    void deleteByDocumentId(String documentId);
}
