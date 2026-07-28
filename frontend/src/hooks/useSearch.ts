"use client";

import { useState, useCallback } from "react";
import type {
  SearchRequest,
  SearchResponse,
  SearchMode,
  SearchFilters,
} from "@/types";
import { search, semanticSearch } from "@/lib/api";

interface UseSearchState {
  query: string;
  mode: SearchMode;
  filters: SearchFilters;
  page: number;
  pageSize: number;
  results: SearchResponse | null;
  loading: boolean;
  error: string | null;
}

export function useSearch() {
  const [state, setState] = useState<UseSearchState>({
    query: "",
    mode: "hybrid",
    filters: {},
    page: 1,
    pageSize: 20,
    results: null,
    loading: false,
    error: null,
  });

  const executeSearch = useCallback(
    async (query: string, mode?: SearchMode, filters?: SearchFilters) => {
      const searchMode = mode ?? state.mode;
      const searchFilters = filters ?? state.filters;

      setState((prev) => ({
        ...prev,
        query,
        loading: true,
        error: null,
      }));

      try {
        const request: SearchRequest = {
          query,
          mode: searchMode,
          filters: searchFilters,
          page: 1,
          page_size: state.pageSize,
        };

        const response =
          searchMode === "semantic"
            ? await semanticSearch(request)
            : await search(request);

        setState((prev) => ({
          ...prev,
          results: response,
          loading: false,
        }));
      } catch (err) {
        setState((prev) => ({
          ...prev,
          loading: false,
          error: err instanceof Error ? err.message : "Search failed",
        }));
      }
    },
    [state.mode, state.filters, state.pageSize]
  );

  const setPage = useCallback((page: number) => {
    setState((prev) => ({ ...prev, page }));
  }, []);

  const setMode = useCallback((mode: SearchMode) => {
    setState((prev) => ({ ...prev, mode }));
  }, []);

  const setFilters = useCallback((filters: SearchFilters) => {
    setState((prev) => ({ ...prev, filters, page: 1 }));
  }, []);

  const clearResults = useCallback(() => {
    setState((prev) => ({
      ...prev,
      results: null,
      query: "",
      error: null,
    }));
  }, []);

  return {
    ...state,
    executeSearch,
    setPage,
    setMode,
    setFilters,
    clearResults,
  };
}
