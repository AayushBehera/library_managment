"use client";

import { Search, Database, Zap } from "lucide-react";

export function Header() {
  return (
    <header className="border-b border-gray-200 bg-white/80 backdrop-blur-sm sticky top-0 z-40">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-blue-600 rounded-lg">
              <Search className="h-5 w-5 text-white" />
            </div>
            <div>
              <h1 className="text-lg font-bold text-gray-900 leading-tight">
                SearchEngine
              </h1>
              <p className="text-xs text-gray-500 -mt-0.5">
                AI-Powered Document Discovery
              </p>
            </div>
          </div>

          <div className="flex items-center gap-4">
            <div className="hidden sm:flex items-center gap-2 text-xs text-gray-500">
              <Database className="h-3.5 w-3.5" />
              <span>10K+ documents</span>
            </div>
            <div className="hidden sm:flex items-center gap-2 text-xs text-gray-500">
              <Zap className="h-3.5 w-3.5" />
              <span>Hybrid search</span>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}
