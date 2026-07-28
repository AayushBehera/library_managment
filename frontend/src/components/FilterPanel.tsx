"use client";

import { useState } from "react";
import { Filter, X } from "lucide-react";
import type { SearchFilters, FiltersResponse } from "@/types";

interface FilterPanelProps {
  filters: FiltersResponse | null;
  activeFilters: SearchFilters;
  onFiltersChange: (filters: SearchFilters) => void;
}

export function FilterPanel({
  filters,
  activeFilters,
  onFiltersChange,
}: FilterPanelProps) {
  const [isOpen, setIsOpen] = useState(false);

  const toggleArrayFilter = (
    key: keyof SearchFilters,
    value: string
  ) => {
    const current = (activeFilters[key] as string[]) || [];
    const updated = current.includes(value)
      ? current.filter((v) => v !== value)
      : [...current, value];
    onFiltersChange({ ...activeFilters, [key]: updated });
  };

  const activeCount = Object.values(activeFilters).filter(
    (v) => Array.isArray(v) ? v.length > 0 : v !== undefined
  ).length;

  return (
    <div className="relative">
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-2 px-4 py-2 border border-gray-200 rounded-lg text-sm text-gray-600 hover:border-blue-300 transition-colors"
      >
        <Filter className="h-4 w-4" />
        Filters
        {activeCount > 0 && (
          <span className="px-1.5 py-0.5 bg-blue-600 text-white text-xs rounded-full">
            {activeCount}
          </span>
        )}
      </button>

      {isOpen && filters && (
        <div className="absolute top-full left-0 mt-2 w-80 bg-white border border-gray-200 rounded-xl shadow-xl z-50 p-4 max-h-96 overflow-y-auto">
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-semibold text-gray-900">Filters</h3>
            <button
              onClick={() => setIsOpen(false)}
              className="text-gray-400 hover:text-gray-600"
            >
              <X className="h-4 w-4" />
            </button>
          </div>

          {/* Domains */}
          {filters.domains.length > 0 && (
            <div className="mb-4">
              <h4 className="text-xs font-medium text-gray-500 uppercase mb-2">
                Domain
              </h4>
              <div className="flex flex-wrap gap-1">
                {filters.domains.map((d) => (
                  <button
                    key={d.value}
                    onClick={() => toggleArrayFilter("domains", d.value)}
                    className={`px-2 py-1 text-xs rounded-md border transition-colors ${
                      activeFilters.domains?.includes(d.value)
                        ? "bg-blue-600 text-white border-blue-600"
                        : "bg-gray-50 text-gray-600 border-gray-200 hover:border-blue-300"
                    }`}
                  >
                    {d.value} ({d.count})
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Document Types */}
          {filters.doc_types.length > 0 && (
            <div className="mb-4">
              <h4 className="text-xs font-medium text-gray-500 uppercase mb-2">
                Document Type
              </h4>
              <div className="flex flex-wrap gap-1">
                {filters.doc_types.map((d) => (
                  <button
                    key={d.value}
                    onClick={() => toggleArrayFilter("doc_types", d.value)}
                    className={`px-2 py-1 text-xs rounded-md border transition-colors ${
                      activeFilters.doc_types?.includes(d.value)
                        ? "bg-blue-600 text-white border-blue-600"
                        : "bg-gray-50 text-gray-600 border-gray-200 hover:border-blue-300"
                    }`}
                  >
                    {d.value.replace(/_/g, " ")} ({d.count})
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Languages */}
          {filters.languages.length > 0 && (
            <div className="mb-4">
              <h4 className="text-xs font-medium text-gray-500 uppercase mb-2">
                Language
              </h4>
              <div className="flex flex-wrap gap-1">
                {filters.languages.map((d) => (
                  <button
                    key={d.value}
                    onClick={() => toggleArrayFilter("languages", d.value)}
                    className={`px-2 py-1 text-xs rounded-md border transition-colors ${
                      activeFilters.languages?.includes(d.value)
                        ? "bg-blue-600 text-white border-blue-600"
                        : "bg-gray-50 text-gray-600 border-gray-200 hover:border-blue-300"
                    }`}
                  >
                    {d.value} ({d.count})
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Year Range */}
          <div className="mb-4">
            <h4 className="text-xs font-medium text-gray-500 uppercase mb-2">
              Year Range
            </h4>
            <div className="flex items-center gap-2">
              <input
                type="number"
                placeholder="From"
                value={activeFilters.year_from || ""}
                onChange={(e) =>
                  onFiltersChange({
                    ...activeFilters,
                    year_from: e.target.value ? Number(e.target.value) : undefined,
                  })
                }
                className="w-24 px-2 py-1 text-sm border border-gray-200 rounded-md"
              />
              <span className="text-gray-400">-</span>
              <input
                type="number"
                placeholder="To"
                value={activeFilters.year_to || ""}
                onChange={(e) =>
                  onFiltersChange({
                    ...activeFilters,
                    year_to: e.target.value ? Number(e.target.value) : undefined,
                  })
                }
                className="w-24 px-2 py-1 text-sm border border-gray-200 rounded-md"
              />
            </div>
          </div>

          {/* Trust Score */}
          <div className="mb-4">
            <h4 className="text-xs font-medium text-gray-500 uppercase mb-2">
              Min Trust Score
            </h4>
            <input
              type="range"
              min="0"
              max="1"
              step="0.1"
              value={activeFilters.min_trust_score || 0}
              onChange={(e) =>
                onFiltersChange({
                  ...activeFilters,
                  min_trust_score: Number(e.target.value) || undefined,
                })
              }
              className="w-full"
            />
            <div className="text-xs text-gray-500 text-center">
              {activeFilters.min_trust_score || 0}
            </div>
          </div>

          {/* Clear All */}
          {activeCount > 0 && (
            <button
              onClick={() => onFiltersChange({})}
              className="w-full py-2 text-sm text-red-600 hover:text-red-700 transition-colors"
            >
              Clear all filters
            </button>
          )}
        </div>
      )}
    </div>
  );
}
