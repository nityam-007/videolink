"use client";

import { useState, FormEvent, useRef } from "react";
import { Link2, Loader2, Search, X } from "lucide-react";
import { cn, isValidUrl } from "@/lib/utils";

interface UrlInputProps {
  onExtract: (url: string) => void;
  isLoading: boolean;
  className?: string;
}

export function UrlInput({ onExtract, isLoading, className }: UrlInputProps) {
  const [url, setUrl] = useState("");
  const [error, setError] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault();
    const trimmed = url.trim();

    if (!trimmed) {
      setError("Please enter a URL");
      inputRef.current?.focus();
      return;
    }

    const normalized = trimmed.startsWith("http") ? trimmed : `https://${trimmed}`;
    if (!isValidUrl(normalized)) {
      setError("Please enter a valid URL (e.g. https://example.com/video)");
      return;
    }

    setError("");
    onExtract(normalized);
  };

  const handleClear = () => {
    setUrl("");
    setError("");
    inputRef.current?.focus();
  };

  return (
    <div className={cn("w-full space-y-2", className)}>
      <form onSubmit={handleSubmit} className="relative group">
        {/* Glow effect on focus-within */}
        <div className="absolute -inset-0.5 bg-gradient-to-r from-violet-600/20 to-cyan-600/20 rounded-2xl blur-sm opacity-0 group-focus-within:opacity-100 transition-opacity duration-500" />

        <div className="relative flex items-center glass-card rounded-2xl overflow-hidden">
          {/* URL Icon */}
          <div className="flex-shrink-0 pl-5 pr-3">
            <Link2 className="w-5 h-5 text-white/30" />
          </div>

          {/* Input */}
          <input
            ref={inputRef}
            type="text"
            value={url}
            onChange={(e) => {
              setUrl(e.target.value);
              if (error) setError("");
            }}
            onPaste={(e) => {
              const pasted = e.clipboardData.getData("text");
              if (isValidUrl(pasted)) {
                e.preventDefault();
                setUrl(pasted);
                setError("");
              }
            }}
            placeholder="Paste any video page URL — YouTube, Vimeo, or anywhere else"
            className="flex-1 py-5 bg-transparent text-white placeholder-white/25 text-sm sm:text-base focus:outline-none min-w-0"
            disabled={isLoading}
            autoComplete="off"
            spellCheck={false}
          />

          {/* Clear button */}
          {url && !isLoading && (
            <button
              type="button"
              onClick={handleClear}
              className="flex-shrink-0 px-2 text-white/30 hover:text-white/60 transition-colors"
              tabIndex={-1}
            >
              <X className="w-4 h-4" />
            </button>
          )}

          {/* Divider */}
          <div className="w-px h-8 bg-white/10 mx-1 flex-shrink-0" />

          {/* Submit button */}
          <button
            type="submit"
            disabled={isLoading || !url.trim()}
            className={cn(
              "flex-shrink-0 flex items-center gap-2 mx-2 px-5 py-3 rounded-xl font-medium text-sm transition-all duration-200",
              "btn-primary text-white",
              "disabled:opacity-40 disabled:cursor-not-allowed",
              "focus:outline-none focus:ring-2 focus:ring-violet-500/50"
            )}
          >
            {isLoading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                <span className="hidden sm:inline">Extracting…</span>
              </>
            ) : (
              <>
                <Search className="w-4 h-4" />
                <span className="hidden sm:inline">Extract</span>
              </>
            )}
          </button>
        </div>
      </form>

      {/* Error */}
      {error && (
        <p className="text-sm text-red-400 pl-1 animate-fade-in">
          {error}
        </p>
      )}
    </div>
  );
}
