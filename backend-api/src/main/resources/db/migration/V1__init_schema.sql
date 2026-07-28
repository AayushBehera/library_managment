-- Search Engine Database Schema

CREATE TABLE IF NOT EXISTS documents (
    id VARCHAR(36) PRIMARY KEY,
    title VARCHAR(512) NOT NULL,
    abstract_text TEXT,
    doc_type VARCHAR(32),
    domain VARCHAR(128),
    language VARCHAR(16),
    file_type VARCHAR(32),
    source VARCHAR(256),
    source_url VARCHAR(1024),
    trust_score DOUBLE PRECISION DEFAULT 0.5,
    status VARCHAR(16) DEFAULT 'ACTIVE',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    published_at TIMESTAMP
);

CREATE TABLE IF NOT EXISTS document_authors (
    id BIGSERIAL PRIMARY KEY,
    document_id VARCHAR(36) NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    name VARCHAR(256) NOT NULL
);

CREATE TABLE IF NOT EXISTS document_tags (
    id BIGSERIAL PRIMARY KEY,
    document_id VARCHAR(36) NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    key VARCHAR(128) NOT NULL,
    value VARCHAR(256) NOT NULL
);

CREATE TABLE IF NOT EXISTS document_chunks (
    id VARCHAR(48) PRIMARY KEY,
    document_id VARCHAR(36) NOT NULL REFERENCES documents(id) ON DELETE CASCADE,
    chunk_index INT NOT NULL,
    content TEXT NOT NULL,
    embedding BYTEA
);

-- Indexes
CREATE INDEX idx_documents_domain ON documents(domain);
CREATE INDEX idx_documents_doc_type ON documents(doc_type);
CREATE INDEX idx_documents_language ON documents(language);
CREATE INDEX idx_documents_title ON documents USING gin(to_tsvector('english', title));
CREATE INDEX idx_documents_trust ON documents(trust_score);
CREATE INDEX idx_authors_document ON document_authors(document_id);
CREATE INDEX idx_tags_document ON document_tags(document_id);
CREATE INDEX idx_chunks_document ON document_chunks(document_id);
