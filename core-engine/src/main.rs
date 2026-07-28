mod models;
mod index;
mod query;
mod storage;
mod vector;
mod grpc;

use std::sync::Arc;
use index::manager::IndexManager;
use grpc::SearchEngineGrpc;
use tonic::transport::Server;
use searchengine::{
    search_service_server::SearchServiceServer,
    document_service_server::DocumentServiceServer,
    ingestion_service_server::IngestionServiceServer,
    filter_service_server::FilterServiceServer,
    health_service_server::HealthServiceServer,
};

#[tokio::main]
async fn main() {
    env_logger::init();

    let index_manager = Arc::new(IndexManager::new());
    let grpc_service = SearchEngineGrpc::new(index_manager.clone());

    log::info!("Core search engine gRPC server starting on port 50051");

    let addr = "0.0.0.0:50051".parse().expect("Invalid address");

    Server::builder()
        .add_service(SearchServiceServer::new(grpc_service))
        .add_service(DocumentServiceServer::new(grpc_service))
        .add_service(IngestionServiceServer::new(grpc_service))
        .add_service(FilterServiceServer::new(grpc_service))
        .add_service(HealthServiceServer::new(grpc_service))
        .serve(addr)
        .await
        .expect("Server failed");
}
