import type {
  SearchRequest,
  SearchResponse,
  FiltersResponse,
  IngestRequest,
  IngestResponse,
  DocumentMetadata,
  SummaryResponse,
  VerifyResponse,
} from "@/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8080";

async function apiFetch<T>(
  path: string,
  options?: RequestInit
): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
    ...options,
  });

  if (!res.ok) {
    const error = await res.text();
    throw new Error(`API error ${res.status}: ${error}`);
  }

  return res.json();
}

export async function search(request: SearchRequest): Promise<SearchResponse> {
  return apiFetch<SearchResponse>("/search", {
    method: "POST",
    body: JSON.stringify(request),
  });
}

export async function semanticSearch(
  request: SearchRequest
): Promise<SearchResponse> {
  return apiFetch<SearchResponse>("/semantic-search", {
    method: "POST",
    body: JSON.stringify(request),
  });
}

export async function getDocument(
  id: string
): Promise<{ document: DocumentMetadata; chunks: any[]; related_documents: DocumentMetadata[] }> {
  return apiFetch(`/document/${id}`);
}

export async function getRelated(
  id: string,
  limit = 5
): Promise<{ related: any[] }> {
  return apiFetch(`/document/${id}/related?limit=${limit}`);
}

export async function getSummary(
  id: string,
  maxLength = 200
): Promise<SummaryResponse> {
  return apiFetch(`/document/${id}/summary?max_length=${maxLength}`);
}

export async function ingestDocument(
  request: IngestRequest
): Promise<IngestResponse> {
  return apiFetch<IngestResponse>("/ingest", {
    method: "POST",
    body: JSON.stringify(request),
  });
}

export async function verifyDocument(
  id: string
): Promise<VerifyResponse> {
  return apiFetch<VerifyResponse>("/verify", {
    method: "POST",
    body: JSON.stringify({ document_id: id }),
  });
}

export async function getFilters(): Promise<FiltersResponse> {
  return apiFetch<FiltersResponse>("/filters");
}

export async function healthCheck(): Promise<{
  status: string;
  version: string;
  uptime_seconds: number;
}> {
  return apiFetch("/health");
}