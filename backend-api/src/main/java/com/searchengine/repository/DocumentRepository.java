package com.searchengine.repository;

import com.searchengine.entity.DocumentEntity;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface DocumentRepository extends JpaRepository<DocumentEntity, String> {

    Page<DocumentEntity> findByTitleContainingIgnoreCase(String title, Pageable pageable);

    Page<DocumentEntity> findByDomain(String domain, Pageable pageable);

    Page<DocumentEntity> findByDocType(String docType, Pageable pageable);

    Page<DocumentEntity> findByLanguage(String language, Pageable pageable);

    @Query("SELECT d FROM DocumentEntity d WHERE " +
           "(:query IS NULL OR LOWER(d.title) LIKE LOWER(CONCAT('%', :query, '%'))) AND " +
           "(:domain IS NULL OR d.domain = :domain) AND " +
           "(:docType IS NULL OR d.docType = :docType) AND " +
           "(:language IS NULL OR d.language = :language) AND " +
           "(:minTrust IS NULL OR d.trustScore >= :minTrust)")
    Page<DocumentEntity> searchDocuments(
        @Param("query") String query,
        @Param("domain") String domain,
        @Param("docType") String docType,
        @Param("language") String language,
        @Param("minTrust") Double minTrust,
        Pageable pageable
    );

    @Query("SELECT d.domain, COUNT(d) FROM DocumentEntity d GROUP BY d.domain ORDER BY COUNT(d) DESC")
    List<Object[]> countByDomain();

    @Query("SELECT d.docType, COUNT(d) FROM DocumentEntity d GROUP BY d.docType ORDER BY COUNT(d) DESC")
    List<Object[]> countByDocType();

    @Query("SELECT d.language, COUNT(d) FROM DocumentEntity d GROUP BY d.language ORDER BY COUNT(d) DESC")
    List<Object[]> countByLanguage();
}
