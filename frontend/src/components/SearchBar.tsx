"use client";

import { useState, useCallback } from "react";
import { Search, Loader2, Sparkles } from "lucide-react";
import type { SearchMode } from "@/types";

interface SearchBarProps {
  onSearch: (query: string, mode: SearchMode) => void;
  loading?: boolean;
}

const modes: { value: SearchMode; label: string }[] = [
  { value: "hybrid", label: "Hybrid" },
  { value: "keyword", label: "Keyword" },
  { value: "semantic", label: "Semantic" },
  { value: "exact", label: "Exact" },
];

export function SearchBar({ onSearch, loading }: SearchBarProps) {
  const [query, setQuery] = useState("");
  const [mode, setMode] = useState<SearchMode>("hybrid");

  const handleSubmit = useCallback(
    (e: React.FormEvent) => {
      e.preventDefault();
      if (query.trim()) {
        onSearch(query.trim(), mode);
      }
    },
    [query, mode, onSearch]
  );

  return (
    <form onSubmit={handleSubmit} className="w-full max-w-3xl mx-auto">
      <div className="relative">
        <div className="flex items-center rounded-xl border border-gray-200 bg-white shadow-lg hover:shadow-xl transition-shadow">
          <div className="pl-4 text-gray-400">
            {loading ? (
              <Loader2 className="h-5 w-5 animate-spin" />
            ) : (
              <Search className="h-5 w-5" />
            )}
          </div>
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search research papers, books, code, reports..."
            className="flex-1 px-4 py-4 text-lg outline-none bg-transparent"
            disabled={loading}
          />
          <button
            type="submit"
            disabled={loading || !query.trim()}
            className="px-6 py-4 bg-blue-600 text-white font-medium rounded-r-xl hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center gap-2"
          >
            <Sparkles className="h-4 w-4" />
            Search
          </button>
        </div>

        <div className="flex items-center gap-2 mt-3 justify-center">
          <span className="text-xs text-gray-500">Mode:</span>
          {modes.map((m) => (
            <button
              key={m.value}
              type="button"
              onClick={() => setMode(m.value)}
              className={`px-3 py-1 text-xs rounded-full border transition-colors ${
                mode === m.value
                  ? "bg-blue-600 text-white border-blue-600"
                  : "bg-white text-gray-600 border-gray-200 hover:border-blue-300"
              }`}
            >
              {m.label}
            </button>
          ))}
        </div>
      </div>
    </form>
  );
}
