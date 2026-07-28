export type DocumentType =
  | "RESEARCH_PAPER"
  | "BOOK"
  | "REPORT"
  | "ARTICLE"
  | "CODE"
  | "MANUAL"
  | "LEGAL"
  | "NOTE"
  | "THESIS";

export type DocumentStatus = "ACTIVE" | "ARCHIVED" | "DRAFT" | "RETRACTED";

export type SearchMode = "keyword" | "semantic" | "hybrid" | "exact";

export interface DocumentMetadata {
  id: string;
  title: string;
  authors: string[];
  source: string;
  source_url: string;
  doc_type: DocumentType;
  domain: string;
  language: string;
  file_type: string;
  created_at: number;
  updated_at: number;
  published_at: number;
  tags: Record<string, string>;
  status: DocumentStatus;
  trust_score: number;
  abstract_text: string;
  references: string[];
}

export interface SearchFilters {
  domains?: string[];
  doc_types?: string[];
  languages?: string[];
  file_types?: string[];
  authors?: string[];
  year_from?: number;
  year_to?: number;
  min_trust_score?: number;
  min_relevance_score?: number;
  tags?: string[];
}

export interface SearchRequest {
  query: string;
  mode: SearchMode;
  filters?: SearchFilters;
  page: number;
  page_size: number;
}

export interface SearchResult {
  document: DocumentMetadata;
  relevance_score: number;
  trust_score: number;
  confidence_score: number;
  snippet: string;
  ai_explanation: string;
  related_doc_ids: string[];
  highlights: Record<string, string>;
}

export interface SearchResponse {
  results: SearchResult[];
  total_count: number;
  page: number;
  page_size: number;
  query_id: string;
  query_time_ms: number;
  suggested_queries: string[];
  facet_counts: Record<string, number>;
}

export interface FilterOption {
  value: string;
  count: number;
}

export interface FiltersResponse {
  domains: FilterOption[];
  doc_types: FilterOption[];
  languages: FilterOption[];
  file_types: FilterOption[];
  years: FilterOption[];
  authors: FilterOption[];
}

export interface IngestRequest {
  filename: string;
  content_type: string;
  metadata: Record<string, string>;
}

export interface IngestResponse {
  document_id: string;
  success: boolean;
  message: string;
  chunks_created: number;
}

export interface VerifyResponse {
  verified: boolean;
  trust_score: number;
  flags: string[];
  duplicate_ids: string[];
  verification_notes: string;
}

export interface SummaryResponse {
  summary: string;
  key_points: string[];
  confidence: number;
}
