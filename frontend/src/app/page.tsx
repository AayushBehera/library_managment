"use client";

import { useState, useCallback } from "react";
import { Header } from "@/components/Header";
import { SearchBar } from "@/components/SearchBar";
import { SearchResults } from "@/components/SearchResults";
import { FilterPanel } from "@/components/FilterPanel";
import { DocumentPreview } from "@/components/DocumentPreview";
import { useSearch } from "@/hooks/useSearch";
import { useFilters } from "@/hooks/useFilters";
import type { SearchMode } from "@/types";

export default function HomePage() {
  const {
    query,
    mode,
    filters: activeFilters,
    results,
    loading,
    error,
    executeSearch,
    setFilters,
  } = useSearch();

  const { filters } = useFilters();
  const [selectedDocId, setSelectedDocId] = useState<string | null>(null);

  const handleSearch = useCallback(
    (q: string, m: SearchMode) => {
      executeSearch(q, m, activeFilters);
    },
    [executeSearch, activeFilters]
  );

  const hasSearched = results !== null;

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Hero / Search Section */}
        <div
          className={`flex flex-col items-center transition-all duration-500 ${
            hasSearched ? "pt-8 pb-6" : "pt-32 pb-16"
          }`}
        >
          {!hasSearched && (
            <div className="text-center mb-8">
              <h2 className="text-4xl font-bold text-gray-900 mb-3">
                Search smarter, find faster
              </h2>
              <p className="text-lg text-gray-500 max-w-xl mx-auto">
                AI-powered hybrid search across research papers, books, code,
                reports, and technical knowledge
              </p>
            </div>
          )}

          <SearchBar onSearch={handleSearch} loading={loading} />
        </div>

        {/* Results Section */}
        {hasSearched && (
          <div className="pb-16">
            {/* Stats Bar */}
            <div className="flex items-center justify-between mb-4">
              <div className="text-sm text-gray-500">
                {results.total_count.toLocaleString()} results
                {results.query_time_ms > 0 && (
                  <span className="ml-2">
                    in {Math.round(results.query_time_ms)}ms
                  </span>
                )}
              </div>

              <div className="flex items-center gap-3">
                <FilterPanel
                  filters={filters}
                  activeFilters={activeFilters}
                  onFiltersChange={setFilters}
                />
              </div>
            </div>

            {/* Error */}
            {error && (
              <div className="p-4 bg-red-50 border border-red-200 rounded-xl mb-4 text-sm text-red-700">
                {error}
              </div>
            )}

            {/* Suggested Queries */}
            {results.suggested_queries.length > 0 && (
              <div className="mb-4 flex items-center gap-2 flex-wrap">
                <span className="text-xs text-gray-500">Try:</span>
                {results.suggested_queries.map((sq) => (
                  <button
                    key={sq}
                    onClick={() => handleSearch(sq, mode)}
                    className="px-3 py-1 text-xs bg-white border border-gray-200 rounded-full text-gray-600 hover:border-blue-300 transition-colors"
                  >
                    {sq}
                  </button>
                ))}
              </div>
            )}

            {/* Results */}
            <SearchResults
              results={results.results}
              onSelect={setSelectedDocId}
            />
          </div>
        )}
      </main>

      {/* Document Preview Panel */}
      {selectedDocId && (
        <DocumentPreview
          documentId={selectedDocId}
          onClose={() => setSelectedDocId(null)}
        />
      )}
    </div>
  );
}
