use tonic::{transport::Server, Request, Response, Status};
use searchengine::{
    search_service_server::{SearchService, SearchServiceServer},
    document_service_server::{DocumentService, DocumentServiceServer},
    ingestion_service_server::{IngestionService, IngestionServiceServer},
    filter_service_server::{FilterService, FilterServiceServer},
    health_service_server::{HealthService, HealthServiceServer},
};
use std::sync::Arc;
use index::manager::IndexManager;
use models::document::{DocumentMetadata, DocumentChunk};
use models::query::{SearchQuery, SearchMode, SearchFilters};
use chrono::{DateTime, Utc};

pub struct SearchEngineGrpc {
    index_manager: Arc<IndexManager>,
}

impl SearchEngineGrpc {
    pub fn new(index_manager: Arc<IndexManager>) -> Self {
        Self { index_manager }
    }
}

#[tonic::async_trait]
impl SearchService for SearchEngineGrpc {
    async fn search(
        &self,
        request: Request<searchengine::SearchRequest>,
    ) -> Result<Response<searchengine::SearchResponse>, Status> {
        let req = request.into_inner();
        
        let search_query = SearchQuery {
            query: req.query,
            mode: SearchMode::from_str(&req.mode.to_string()),
            filters: None, // Will implement filters later
            page: req.page as u32,
            page_size: req.page_size as u32,
        };

        let response = query::executer::execute_search(&self.index_manager, &search_query).await;

        let results = response
            .results
            .into_iter()
            .map(|r| searchengine::SearchResult {
                document: convert_metadata(r.document),
                relevance_score: r.relevance_score,
                trust_score: r.trust_score,
                confidence_score: r.confidence_score,
                snippet: r.snippet,
                ai_explanation: r.ai_explanation,
                related_doc_ids: r.related_doc_ids,
                highlights: r.highlights,
            })
            .collect();

        let response = searchengine::SearchResponse {
            results,
            total_count: response.total_count,
            page: response.page,
            page_size: response.page_size,
            query_id: "".to_string(),
            request_id: req.request_id,
            query_time_ms: response.query_time_ms,
            suggested_queries: vec![],
            facet_counts: std::collections::HashMap::new(),
        };

        Ok(Response::new(response))
    }

    async fn semantic_search(
        &self,
        request: Request<searchengine::SearchRequest>,
    ) -> Result<Response<searchengine::SearchResponse>, Status> {
        // For now, call regular search with semantic mode
        self.search(request).await
    }
}

#[tonic::async_trait]
impl DocumentService for SearchEngineGrpc {
    async fn get_document(
        &self,
        request: Request<searchengine::GetDocumentRequest>,
    ) -> Result<Response<searchengine::GetDocumentResponse>, Status> {
        let req = request.into_inner();
        let doc_id = req.document_id;

        match self.index_manager.get_document(&doc_id).await {
            Some(doc) => {
                let chunks = self.index_manager.get_chunks(&doc_id).await;
                let related = vec![]; // TODO: Implement related documents

                let response = searchengine::GetDocumentResponse {
                    document: convert_metadata(doc),
                    chunks: chunks
                        .into_iter()
                        .map(|c| searchengine::DocumentChunk {
                            id: c.id,
                            document_id: c.document_id,
                            chunk_index: c.chunk_index,
                            content: c.content,
                            embedding: vec![], // TODO: Load embeddings
                            metadata: c.metadata,
                        })
                        .collect(),
                    related_documents: vec![],
                };

                Ok(Response::new(response))
            }
            None => Err(Status::not_found(format!("Document not found: {}", doc_id))),
        }
    }

    async fn get_related(
        &self,
        request: Request<searchengine::GetRelatedRequest>,
    ) -> Result<Response<searchengine::GetRelatedResponse>, Status> {
        let req = request.into_inner();
        let doc_id = req.document_id;
        let limit = req.limit as usize;

        // TODO: Implement related documents search
        let related = vec![];

        let response = searchengine::GetRelatedResponse { related };

        Ok(Response::new(response))
    }

    async fn get_summary(
        &self,
        request: Request<searchengine::GetSummaryRequest>,
    ) -> Result<Response<searchengine::GetSummaryResponse>, Status> {
        let req = request.into_inner();
        let doc_id = req.document_id;
        let max_length = req.max_length as usize;

        // TODO: Implement document summary
        let summary = String::new();
        let key_points = vec![];
        let confidence = 0.0;

        let response = searchengine::GetSummaryResponse {
            summary,
            key_points,
            confidence,
        };

        Ok(Response::new(response))
    }
}

#[tonic::async_trait]
impl IngestionService for SearchEngineGrpc {
    async fn ingest(
        &self,
        request: Request<searchengine::IngestRequest>,
    ) -> Result<Response<searchengine::IngestResponse>, Status> {
        let req = request.into_inner();
        let doc_id = req.document_id.clone();
        let content = String::from_utf8_lossy(&req.content).to_string();
        let title = req.filename.clone().unwrap_or_else(|| doc_id.clone());
        let generate_embeddings = req.generate_embeddings;

        let metadata = DocumentMetadata {
            id: doc_id.clone(),
            title: title.clone(),
            authors: vec!["Unknown".to_string()],
            doc_type: "DOCUMENT".to_string(),
            domain: "general".to_string(),
            language: "en".to_string(),
            ..Default::default()
        };

        let chunk = DocumentChunk {
            id: format!("{}-0", doc_id),
            document_id: doc_id.clone(),
            chunk_index: 0,
            content: content.clone(),
            embedding: None,
            metadata: std::collections::HashMap::new(),
        };

        self.index_manager.index_document(metadata, vec![chunk]).await;

        let response = searchengine::IngestResponse {
            document_id: doc_id,
            success: true,
            message: format!("Document '{}' ingested successfully", title),
            chunks_created: 1,
            metadata: convert_metadata(metadata),
        };

        Ok(Response::new(response))
    }

    async fn verify(
        &self,
        request: Request<searchengine::VerifyRequest>,
    ) -> Result<Response<searchengine::VerifyResponse>, Status> {
        let req = request.into_inner();
        let doc_id = req.document_id;
        let source_url = req.source_url;

        // TODO: Implement verification logic
        let response = searchengine::VerifyResponse {
            verified: false,
            trust_score: 0.0,
            flags: vec![],
            duplicate_ids: vec![],
            verification_notes: "Verification not implemented yet".to_string(),
        };

        Ok(Response::new(response))
    }
}

#[tonic::async_trait]
impl FilterService for SearchEngineGrpc {
    async fn get_filters(
        &self,
        request: Request<searchengine::GetFiltersRequest>,
    ) -> Result<Response<searchengine::GetFiltersResponse>, Status> {
        let req = request.into_inner();
        let domain = req.domain;

        // TODO: Implement filter logic
        let response = searchengine::GetFiltersResponse {
            domains: vec![],
            doc_types: vec![],
            languages: vec![],
            file_types: vec![],
            years: vec![],
            authors: vec![],
        };

        Ok(Response::new(response))
    }
}

#[tonic::async_trait]
impl HealthService for SearchEngineGrpc {
    async fn check(
        &self,
        request: Request<searchengine::HealthCheckRequest>,
    ) -> Result<Response<searchengine::HealthCheckResponse>, Status> {
        let count = self.index_manager.doc_count().await;
        let uptime = std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap()
            .as_secs();

        let response = searchengine::HealthCheckResponse {
            status: "healthy".to_string(),
            version: "1.0.0".to_string(),
            uptime_seconds: uptime,
            dependencies: std::collections::HashMap::new(),
        };

        Ok(Response::new(response))
    }
}

fn convert_metadata(metadata: models::document::DocumentMetadata) -> searchengine::DocumentMetadata {
    let doc_type = match metadata.doc_type.as_str() {
        "DOCUMENT" => searchengine::DocumentType::DOCUMENT_TYPE_UNSPECIFIED,
        _ => searchengine::DocumentType::DOCUMENT_TYPE_UNSPECIFIED,
    };

    let status = match metadata.status.as_str() {
        "ACTIVE" => searchengine::DocumentStatus::DOCUMENT_STATUS_ACTIVE,
        "ARCHIVED" => searchengine::DocumentStatus::DOCUMENT_STATUS_ARCHIVED,
        "DRAFT" => searchengine::DocumentStatus::DOCUMENT_STATUS_DRAFT,
        "RETRACTED" => searchengine::DocumentStatus::DOCUMENT_STATUS_RETRACTED,
        _ => searchengine::DocumentStatus::DOCUMENT_STATUS_UNSPECIFIED,
    };

    searchengine::DocumentMetadata {
        id: metadata.id,
        title: metadata.title,
        authors: metadata.authors,
        source: metadata.source,
        source_url: metadata.source_url,
        doc_type,
        domain: metadata.domain,
        language: metadata.language,
        file_type: metadata.file_type,
        created_at: metadata.created_at,
        updated_at: metadata.updated_at,
        published_at: metadata.published_at,
        tags: metadata.tags,
        extra: metadata.extra,
        status,
        trust_score: metadata.trust_score,
        abstract_text: metadata.abstract_text,
        references: metadata.references,
    }
}