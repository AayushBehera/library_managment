"use client";

import { useState, useEffect } from "react";
import type { FiltersResponse } from "@/types";
import { getFilters } from "@/lib/api";

export function useFilters() {
  const [filters, setFilters] = useState<FiltersResponse | null>(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setLoading(true);
    getFilters()
      .then(setFilters)
      .catch(() => setFilters(null))
      .finally(() => setLoading(false));
  }, []);

  return { filters, loading };
}
