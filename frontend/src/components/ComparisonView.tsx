"use client";

import { FileText, Shield } from "lucide-react";
import type { DocumentMetadata } from "@/types";
import { formatScore, docTypeLabel } from "@/lib/utils";

interface ComparisonViewProps {
  documents: DocumentMetadata[];
  onClose: () => void;
}

export function ComparisonView({ documents, onClose }: ComparisonViewProps) {
  if (documents.length < 2) {
    return (
      <div className="p-8 text-center text-gray-500">
        Select at least 2 documents to compare
      </div>
    );
  }

  return (
    <div className="fixed inset-0 bg-black/30 z-50 flex items-center justify-center p-8">
      <div
        className="absolute inset-0"
        onClick={onClose}
      />
      <div className="relative bg-white rounded-xl shadow-2xl max-w-4xl w-full max-h-[80vh] overflow-auto">
        <div className="sticky top-0 bg-white border-b border-gray-200 p-4 flex items-center justify-between">
          <h2 className="text-lg font-semibold">Compare Documents</h2>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600"
          >
            Close
          </button>
        </div>

        <div className="p-4">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="text-left py-3 px-4 text-gray-500 font-medium w-40">
                    Property
                  </th>
                  {documents.slice(0, 3).map((doc) => (
                    <th
                      key={doc.id}
                      className="text-left py-3 px-4 font-medium text-gray-900"
                    >
                      <div className="flex items-center gap-2">
                        <FileText className="h-4 w-4 text-blue-600" />
                        <span className="truncate max-w-[200px]">
                          {doc.title}
                        </span>
                      </div>
                    </th>
                  ))}
                </tr>
              </thead>
              <tbody>
                <tr className="border-b border-gray-100">
                  <td className="py-3 px-4 text-gray-500">Authors</td>
                  {documents.slice(0, 3).map((doc) => (
                    <td key={doc.id} className="py-3 px-4">
                      {doc.authors.join(", ")}
                    </td>
                  ))}
                </tr>
                <tr className="border-b border-gray-100">
                  <td className="py-3 px-4 text-gray-500">Type</td>
                  {documents.slice(0, 3).map((doc) => (
                    <td key={doc.id} className="py-3 px-4">
                      {docTypeLabel(doc.doc_type)}
                    </td>
                  ))}
                </tr>
                <tr className="border-b border-gray-100">
                  <td className="py-3 px-4 text-gray-500">Domain</td>
                  {documents.slice(0, 3).map((doc) => (
                    <td key={doc.id} className="py-3 px-4">
                      {doc.domain}
                    </td>
                  ))}
                </tr>
                <tr className="border-b border-gray-100">
                  <td className="py-3 px-4 text-gray-500">Trust Score</td>
                  {documents.slice(0, 3).map((doc) => (
                    <td key={doc.id} className="py-3 px-4">
                      <div className="flex items-center gap-1">
                        <Shield className="h-3.5 w-3.5" />
                        {formatScore(doc.trust_score)}
                      </div>
                    </td>
                  ))}
                </tr>
                <tr>
                  <td className="py-3 px-4 text-gray-500">Abstract</td>
                  {documents.slice(0, 3).map((doc) => (
                    <td key={doc.id} className="py-3 px-4 text-gray-600">
                      {doc.abstract_text
                        ? doc.abstract_text.slice(0, 200) + "..."
                        : "N/A"}
                    </td>
                  ))}
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
}
