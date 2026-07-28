"use client";

import { FileText, BookOpen, Code, Scale, GraduationCap, Newspaper, FileCheck, StickyNote, BookMarked } from "lucide-react";
import type { SearchResult, DocumentType } from "@/types";
import { formatScore, truncate, docTypeLabel } from "@/lib/utils";

interface SearchResultsProps {
  results: SearchResult[];
  onSelect: (docId: string) => void;
}

const docTypeIcons: Record<DocumentType, typeof FileText> = {
  RESEARCH_PAPER: GraduationCap,
  BOOK: BookOpen,
  REPORT: FileCheck,
  ARTICLE: Newspaper,
  CODE: Code,
  MANUAL: BookMarked,
  LEGAL: Scale,
  NOTE: StickyNote,
  THESIS: BookMarked,
};

function TrustBadge({ score }: { score: number }) {
  const color =
    score >= 0.8
      ? "bg-green-100 text-green-700"
      : score >= 0.5
        ? "bg-yellow-100 text-yellow-700"
        : "bg-red-100 text-red-700";

  return (
    <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${color}`}>
      Trust {formatScore(score)}
    </span>
  );
}

function ConfidenceBar({ score }: { score: number }) {
  return (
    <div className="flex items-center gap-2">
      <div className="w-16 h-1.5 bg-gray-200 rounded-full overflow-hidden">
        <div
          className="h-full bg-blue-500 rounded-full transition-all"
          style={{ width: `${score * 100}%` }}
        />
      </div>
      <span className="text-xs text-gray-500">{formatScore(score)}</span>
    </div>
  );
}

export function SearchResults({ results, onSelect }: SearchResultsProps) {
  if (results.length === 0) {
    return (
      <div className="text-center py-16 text-gray-500">
        <FileText className="h-12 w-12 mx-auto mb-4 text-gray-300" />
        <p className="text-lg">No results found</p>
        <p className="text-sm mt-1">Try adjusting your search query or filters</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {results.map((result) => {
        const Icon = docTypeIcons[result.document.doc_type] || FileText;

        return (
          <div
            key={result.document.id}
            onClick={() => onSelect(result.document.id)}
            className="group p-5 border border-gray-200 rounded-xl bg-white hover:border-blue-300 hover:shadow-md transition-all cursor-pointer"
          >
            <div className="flex items-start gap-4">
              <div className="p-2 bg-blue-50 rounded-lg text-blue-600 group-hover:bg-blue-100 transition-colors">
                <Icon className="h-5 w-5" />
              </div>

              <div className="flex-1 min-w-0">
                <div className="flex items-start justify-between gap-3">
                  <h3 className="text-base font-semibold text-gray-900 group-hover:text-blue-600 transition-colors">
                    {result.document.title}
                  </h3>
                  <TrustBadge score={result.trust_score} />
                </div>

                <div className="flex items-center gap-3 mt-1 text-sm text-gray-500">
                  <span>{result.document.authors.join(", ")}</span>
                  <span className="text-gray-300">|</span>
                  <span>{docTypeLabel(result.document.doc_type)}</span>
                  <span className="text-gray-300">|</span>
                  <span>{result.document.domain}</span>
                  {result.document.published_at > 0 && (
                    <>
                      <span className="text-gray-300">|</span>
                      <span>{new Date(result.document.published_at * 1000).getFullYear()}</span>
                    </>
                  )}
                </div>

                {result.snippet && (
                  <p className="mt-2 text-sm text-gray-600 leading-relaxed">
                    {truncate(result.snippet, 200)}
                  </p>
                )}

                {result.ai_explanation && (
                  <p className="mt-2 text-xs text-blue-600 italic">
                    {truncate(result.ai_explanation, 150)}
                  </p>
                )}

                <div className="flex items-center gap-4 mt-3">
                  <ConfidenceBar score={result.confidence_score} />
                  <span className="text-xs text-gray-400">
                    Relevance: {formatScore(result.relevance_score)}
                  </span>
                  {result.related_doc_ids.length > 0 && (
                    <span className="text-xs text-gray-400">
                      {result.related_doc_ids.length} related
                    </span>
                  )}
                </div>
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
}
