"use client";

import { useState } from "react";
import { Zap, Shield, Globe, Clock, Github, ChevronDown } from "lucide-react";
import { UrlInput } from "@/components/shared/UrlInput";
import { ResultsDisplay } from "@/components/shared/ResultsDisplay";
import { ResultsSkeleton } from "@/components/shared/ResultsSkeleton";
import { RecentSearches } from "@/components/shared/RecentSearches";
import { useExtractor } from "@/hooks/useExtractor";
import { useToast } from "@/components/ui/toaster";

const SUPPORTED_FORMATS = ["MP4", "WebM", "HLS", "DASH", "Ogg", "AVI", "MKV"];

const FEATURES = [
  {
    icon: Zap,
    title: "Instant extraction",
    desc: "Multi-strategy engine scans video tags, metadata, scripts, and JSON-LD in milliseconds.",
    color: "text-violet-400",
  },
  {
    icon: Shield,
    title: "Privacy first",
    desc: "We don't store your extracted videos. History is IP-based and yours to delete anytime.",
    color: "text-cyan-400",
  },
  {
    icon: Globe,
    title: "Any website",
    desc: "Works on HTML5 players, custom streaming setups, and JavaScript-rendered pages.",
    color: "text-emerald-400",
  },
];

export default function HomePage() {
  const [historyRefreshKey, setHistoryRefreshKey] = useState(0);
  const { status, result, error, extract, reset } = useExtractor();
  const { toast } = useToast();

  const handleExtract = async (url: string) => {
    await extract(url);
    if (status !== "error") {
      setHistoryRefreshKey((k) => k + 1);
    }
  };

  const handleError = (err: string) => {
    toast({
      title: "Extraction failed",
      description: err,
      variant: "destructive",
    });
  };

  // Show toast on error
  if (error && status === "error") {
    // Handled inline
  }

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="flex items-center justify-between px-6 py-5 max-w-6xl mx-auto w-full">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg btn-primary flex items-center justify-center text-white text-sm font-bold">
            V
          </div>
          <span className="font-semibold text-white/90 text-lg tracking-tight">VideoLink</span>
        </div>
        <nav className="hidden sm:flex items-center gap-6 text-sm text-white/50">
          <a href="#how-it-works" className="hover:text-white/80 transition-colors">How it works</a>
          <a href="#formats" className="hover:text-white/80 transition-colors">Formats</a>
          <a
            href="https://github.com/yourusername/videolink"
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-1.5 hover:text-white/80 transition-colors"
          >
            <Github className="w-4 h-4" />
            GitHub
          </a>
        </nav>
      </header>

      <main className="flex-1 flex flex-col items-center px-4 pb-20">
        {/* Hero */}
        <section className="w-full max-w-3xl mx-auto pt-16 pb-12 text-center space-y-6">
          {/* Badge */}
          <div className="inline-flex items-center gap-2 glass px-4 py-1.5 rounded-full text-xs text-white/50">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
            Open source · Self-hostable
          </div>

          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold tracking-tight text-white leading-[1.1]">
            Extract videos from{" "}
            <span className="gradient-text">any webpage</span>
          </h1>

          <p className="text-white/50 text-lg max-w-xl mx-auto leading-relaxed">
            Paste a URL. Get direct download links for every video on the page —
            all qualities, all formats, no extensions needed.
          </p>

          {/* Format pills */}
          <div className="flex flex-wrap justify-center gap-2">
            {SUPPORTED_FORMATS.map((fmt) => (
              <span
                key={fmt}
                className="glass px-3 py-1 rounded-full text-xs text-white/40 font-mono"
              >
                {fmt}
              </span>
            ))}
          </div>
        </section>

        {/* Main extractor */}
        <div className="w-full max-w-3xl space-y-6">
          <UrlInput
            onExtract={handleExtract}
            isLoading={status === "loading"}
          />

          {/* Loading skeleton */}
          {status === "loading" && <ResultsSkeleton />}

          {/* Error state */}
          {status === "error" && error && (
            <div className="glass-card rounded-2xl p-6 border-red-500/20 animate-fade-in">
              <div className="flex items-start gap-4">
                <div className="text-3xl flex-shrink-0">⚠️</div>
                <div>
                  <h3 className="text-white/80 font-semibold mb-1">Extraction failed</h3>
                  <p className="text-white/50 text-sm">{error}</p>
                  <button
                    onClick={reset}
                    className="mt-3 text-violet-400 hover:text-violet-300 text-sm transition-colors"
                  >
                    Try again →
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* Results */}
          {status === "success" && result && (
            <ResultsDisplay result={result} />
          )}

          {/* Recent searches — show when idle */}
          {(status === "idle" || status === "error") && (
            <div className="space-y-3">
              <div className="flex items-center gap-2 text-white/40">
                <Clock className="w-4 h-4" />
                <span className="text-sm font-medium">Recent extractions</span>
              </div>
              <RecentSearches
                onSelect={handleExtract}
                refreshKey={historyRefreshKey}
              />
            </div>
          )}
        </div>

        {/* Features */}
        <section
          id="how-it-works"
          className="w-full max-w-3xl mt-24 space-y-8"
        >
          <div className="flex items-center justify-center gap-3 text-white/20 text-sm">
            <div className="h-px flex-1 bg-white/10" />
            <span>How it works</span>
            <div className="h-px flex-1 bg-white/10" />
          </div>

          <div className="grid sm:grid-cols-3 gap-4">
            {FEATURES.map((feature) => (
              <div key={feature.title} className="glass-card rounded-2xl p-5 space-y-3">
                <feature.icon className={`w-5 h-5 ${feature.color}`} />
                <h3 className="text-white/80 font-semibold text-sm">{feature.title}</h3>
                <p className="text-white/40 text-sm leading-relaxed">{feature.desc}</p>
              </div>
            ))}
          </div>
        </section>

        {/* Extraction methods */}
        <section id="formats" className="w-full max-w-3xl mt-12 space-y-4">
          <div className="glass-card rounded-2xl p-6 space-y-4">
            <h3 className="text-white/70 font-semibold text-sm uppercase tracking-wider">
              Extraction sources
            </h3>
            <div className="grid sm:grid-cols-2 gap-3 text-sm text-white/50">
              {[
                "HTML5 <video> and <source> tags",
                "Open Graph og:video metadata",
                "Twitter Card player streams",
                "JSON-LD VideoObject schemas",
                "JavaScript-embedded MP4/WebM URLs",
                "HLS (.m3u8) playlists",
                "DASH (.mpd) manifests",
                "Data attribute src references",
              ].map((method) => (
                <div key={method} className="flex items-center gap-2">
                  <div className="w-1.5 h-1.5 rounded-full bg-violet-400/60 flex-shrink-0" />
                  {method}
                </div>
              ))}
            </div>
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="py-8 px-6 border-t border-white/5 text-center text-white/20 text-xs">
        <p>VideoLink · Open source video extraction tool · Use responsibly</p>
      </footer>
    </div>
  );
}
