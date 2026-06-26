"use client";

import { useState, useCallback } from "react";
import { extractVideos, ApiError } from "@/lib/api";
import type { ExtractResponse, ExtractionStatus } from "@/types";

interface UseExtractorReturn {
  status: ExtractionStatus;
  result: ExtractResponse | null;
  error: string | null;
  extract: (url: string) => Promise<void>;
  reset: () => void;
}

export function useExtractor(): UseExtractorReturn {
  const [status, setStatus] = useState<ExtractionStatus>("idle");
  const [result, setResult] = useState<ExtractResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const extract = useCallback(async (url: string) => {
    setStatus("loading");
    setError(null);
    setResult(null);

    try {
      const data = await extractVideos(url);
      setResult(data);
      setStatus("success");
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.detail || err.message);
        if (err.status === 429) {
          setError("Rate limit exceeded. Please wait a moment before trying again.");
        }
      } else {
        setError("Failed to connect to the server. Please try again.");
      }
      setStatus("error");
    }
  }, []);

  const reset = useCallback(() => {
    setStatus("idle");
    setResult(null);
    setError(null);
  }, []);

  return { status, result, error, extract, reset };
}
