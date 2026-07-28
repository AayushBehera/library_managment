"use client";

import { useState, useEffect } from "react";
import {
  X,
  ExternalLink,
  Shield,
  FileText,
  Loader2,
  ThumbsUp,
  ThumbsDown,
  LinkIcon,
} from "lucide-react";
import type { DocumentMetadata, SummaryResponse, VerifyResponse } from "@/types";
import { getDocument, getSummary, verifyDocument } from "@/lib/api";
import { formatScore, docTypeLabel } from "@/lib/utils";

interface DocumentPreviewProps {
  documentId: string;
  onClose: () => void;
}

export function DocumentPreview({ documentId, onClose }: DocumentPreviewProps) {
  const [doc, setDoc] = useState<DocumentMetadata | null>(null);
  const [summary, setSummary] = useState<SummaryResponse | null>(null);
  const [verification, setVerification] = useState<VerifyResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"overview" | "summary" | "verify">(
    "overview"
  );

  useEffect(() => {
    setLoading(true);
    getDocument(documentId)
      .then((res) => setDoc(res.document))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [documentId]);

  const loadSummary = () => {
    if (!summary) {
      getSummary(documentId).then(setSummary).catch(() => {});
    }
  };

  const loadVerification = () => {
    if (!verification) {
      verifyDocument(documentId).then(setVerification).catch(() => {});
    }
  };

  const handleTabChange = (tab: "overview" | "summary" | "verify") => {
    setActiveTab(tab);
    if (tab === "summary") loadSummary();
    if (tab === "verify") loadVerification();
  };

  if (loading) {
    return (
      <div className="fixed inset-0 bg-black/30 z-50 flex items-center justify-center">
        <div className="bg-white rounded-xl p-8 shadow-2xl">
          <Loader2 className="h-8 w-8 animate-spin text-blue-600 mx-auto" />
        </div>
      </div>
    );
  }

  if (!doc) return null;

  return (
    <div className="fixed inset-0 bg-black/30 z-50 flex justify-end">
      <div
        className="absolute inset-0"
        onClick={onClose}
      />
      <div className="relative w-full max-w-lg bg-white h-full shadow-2xl overflow-y-auto">
        {/* Header */}
        <div className="sticky top-0 bg-white border-b border-gray-200 p-4 flex items-center justify-between z-10">
          <h2 className="text-lg font-semibold text-gray-900 truncate pr-4">
            {doc.title}
          </h2>
          <button
            onClick={onClose}
            className="p-1 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <X className="h-5 w-5 text-gray-500" />
          </button>
        </div>

        {/* Tabs */}
        <div className="border-b border-gray-200 px-4">
          <div className="flex gap-4">
            {(["overview", "summary", "verify"] as const).map((tab) => (
              <button
                key={tab}
                onClick={() => handleTabChange(tab)}
                className={`py-3 text-sm font-medium border-b-2 transition-colors ${
                  activeTab === tab
                    ? "border-blue-600 text-blue-600"
                    : "border-transparent text-gray-500 hover:text-gray-700"
                }`}
              >
                {tab.charAt(0).toUpperCase() + tab.slice(1)}
              </button>
            ))}
          </div>
        </div>

        {/* Content */}
        <div className="p-4">
          {activeTab === "overview" && (
            <div className="space-y-4">
              <div>
                <h3 className="text-sm font-medium text-gray-500">Authors</h3>
                <p className="text-gray-900">{doc.authors.join(", ")}</p>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <h3 className="text-sm font-medium text-gray-500">Type</h3>
                  <p className="text-gray-900">{docTypeLabel(doc.doc_type)}</p>
                </div>
                <div>
                  <h3 className="text-sm font-medium text-gray-500">Domain</h3>
                  <p className="text-gray-900">{doc.domain}</p>
                </div>
                <div>
                  <h3 className="text-sm font-medium text-gray-500">Language</h3>
                  <p className="text-gray-900">{doc.language}</p>
                </div>
                <div>
                  <h3 className="text-sm font-medium text-gray-500">File Type</h3>
                  <p className="text-gray-900">{doc.file_type}</p>
                </div>
              </div>

              {doc.trust_score > 0 && (
                <div className="flex items-center gap-2 p-3 bg-gray-50 rounded-lg">
                  <Shield className="h-5 w-5 text-gray-500" />
                  <span className="text-sm text-gray-600">Trust Score:</span>
                  <span className="font-medium">{formatScore(doc.trust_score)}</span>
                </div>
              )}

              {doc.abstract_text && (
                <div>
                  <h3 className="text-sm font-medium text-gray-500 mb-1">Abstract</h3>
                  <p className="text-sm text-gray-700 leading-relaxed">
                    {doc.abstract_text}
                  </p>
                </div>
              )}

              {Object.keys(doc.tags).length > 0 && (
                <div>
                  <h3 className="text-sm font-medium text-gray-500 mb-1">Tags</h3>
                  <div className="flex flex-wrap gap-1">
                    {Object.entries(doc.tags).map(([k, v]) => (
                      <span
                        key={k}
                        className="px-2 py-0.5 bg-gray-100 text-gray-600 text-xs rounded-md"
                      >
                        {k}: {v}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {doc.source_url && (
                <a
                  href={doc.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="flex items-center gap-2 text-blue-600 hover:text-blue-700 text-sm"
                >
                  <ExternalLink className="h-4 w-4" />
                  View source
                </a>
              )}
            </div>
          )}

          {activeTab === "summary" && (
            <div className="space-y-4">
              {summary ? (
                <>
                  <div>
                    <h3 className="text-sm font-medium text-gray-500 mb-1">
                      AI Summary
                    </h3>
                    <p className="text-sm text-gray-700 leading-relaxed">
                      {summary.summary}
                    </p>
                  </div>
                  {summary.key_points.length > 0 && (
                    <div>
                      <h3 className="text-sm font-medium text-gray-500 mb-1">
                        Key Points
                      </h3>
                      <ul className="space-y-1">
                        {summary.key_points.map((point, i) => (
                          <li
                            key={i}
                            className="text-sm text-gray-700 flex items-start gap-2"
                          >
                            <ThumbsUp className="h-3 w-3 mt-1 text-green-500 flex-shrink-0" />
                            {point}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                  <div className="text-xs text-gray-400">
                    Confidence: {formatScore(summary.confidence)}
                  </div>
                </>
              ) : (
                <div className="flex items-center justify-center py-8">
                  <Loader2 className="h-6 w-6 animate-spin text-blue-600" />
                </div>
              )}
            </div>
          )}

          {activeTab === "verify" && (
            <div className="space-y-4">
              {verification ? (
                <>
                  <div
                    className={`p-4 rounded-lg ${
                      verification.verified
                        ? "bg-green-50 border border-green-200"
                        : "bg-red-50 border border-red-200"
                    }`}
                  >
                    <div className="flex items-center gap-2">
                      {verification.verified ? (
                        <ThumbsUp className="h-5 w-5 text-green-600" />
                      ) : (
                        <ThumbsDown className="h-5 w-5 text-red-600" />
                      )}
                      <span
                        className={`font-medium ${
                          verification.verified
                            ? "text-green-700"
                            : "text-red-700"
                        }`}
                      >
                        {verification.verified
                          ? "Document Verified"
                          : "Verification Issues Found"}
                      </span>
                    </div>
                  </div>

                  <div>
                    <h3 className="text-sm font-medium text-gray-500">
                      Trust Score
                    </h3>
                    <p className="text-lg font-semibold">
                      {formatScore(verification.trust_score)}
                    </p>
                  </div>

                  {verification.flags.length > 0 && (
                    <div>
                      <h3 className="text-sm font-medium text-gray-500 mb-1">
                        Flags
                      </h3>
                      <ul className="space-y-1">
                        {verification.flags.map((flag, i) => (
                          <li
                            key={i}
                            className="text-sm text-amber-700 bg-amber-50 px-2 py-1 rounded"
                          >
                            {flag}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {verification.duplicate_ids.length > 0 && (
                    <div>
                      <h3 className="text-sm font-medium text-gray-500 mb-1">
                        Potential Duplicates
                      </h3>
                      <ul className="space-y-1">
                        {verification.duplicate_ids.map((id) => (
                          <li
                            key={id}
                            className="text-sm text-blue-600 flex items-center gap-1"
                          >
                            <LinkIcon className="h-3 w-3" />
                            {id}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {verification.verification_notes && (
                    <div>
                      <h3 className="text-sm font-medium text-gray-500 mb-1">
                        Notes
                      </h3>
                      <p className="text-sm text-gray-700">
                        {verification.verification_notes}
                      </p>
                    </div>
                  )}
                </>
              ) : (
                <div className="flex items-center justify-center py-8">
                  <Loader2 className="h-6 w-6 animate-spin text-blue-600" />
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
