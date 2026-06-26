"use client";

import { useState } from "react";
import Image from "next/image";
import { Download, Eye, ExternalLink, CheckCircle, Video, Zap } from "lucide-react";
import { cn, getQualityClass, getFormatIcon, getDomain } from "@/lib/utils";
import type { ExtractResponse, VideoItem } from "@/types";
import { VideoPreviewModal } from "./VideoPreviewModal";
import { useToast } from "@/components/ui/toaster";

interface ResultsDisplayProps {
  result: ExtractResponse;
}

export function ResultsDisplay({ result }: ResultsDisplayProps) {
  const [previewVideo, setPreviewVideo] = useState<VideoItem | null>(null);
  const [copiedUrl, setCopiedUrl] = useState<string | null>(null);
  const { toast } = useToast();

  const copyUrl = async (url: string) => {
    try {
      await navigator.clipboard.writeText(url);
      setCopiedUrl(url);
      toast({ title: "Link copied!", variant: "default" });
      setTimeout(() => setCopiedUrl(null), 2000);
    } catch {
      toast({ title: "Failed to copy", variant: "destructive" });
    }
  };

  const { title, thumbnail, videos, url, cached } = result;
  const domain = getDomain(url);

  if (videos.length === 0) {
    return (
      <div className="glass-card rounded-2xl p-12 text-center animate-fade-in">
        <div className="text-5xl mb-4">🔍</div>
        <h3 className="text-white/80 font-semibold text-lg mb-2">No videos found</h3>
        <p className="text-white/40 text-sm max-w-sm mx-auto">
          No extractable video sources were found on this page. The videos may be DRM-protected,
          require authentication, or use a non-standard player.
        </p>
        <a
          href={url}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-2 mt-6 text-violet-400 hover:text-violet-300 text-sm transition-colors"
        >
          <ExternalLink className="w-4 h-4" />
          View original page
        </a>
      </div>
    );
  }

  return (
    <>
      <div className="w-full space-y-3 animate-slide-up">
        {/* Page info header */}
        <div className="glass-card rounded-2xl p-5">
          <div className="flex items-start gap-4">
            {/* Thumbnail */}
            {thumbnail && (
              <div className="relative w-28 h-20 flex-shrink-0 rounded-xl overflow-hidden bg-white/5">
                <Image
                  src={thumbnail}
                  alt={title || "Video thumbnail"}
                  fill
                  className="object-cover"
                  unoptimized
                />
              </div>
            )}

            <div className="flex-1 min-w-0 space-y-2">
              <h2 className="text-white font-semibold text-base leading-snug line-clamp-2">
                {title || domain}
              </h2>

              <a
                href={url}
                target="_blank"
                rel="noopener noreferrer"
                className="text-white/40 text-xs hover:text-violet-400 transition-colors flex items-center gap-1 group"
              >
                <ExternalLink className="w-3 h-3 flex-shrink-0" />
                <span className="truncate">{domain}</span>
              </a>

              <div className="flex flex-wrap items-center gap-2">
                <span className="flex items-center gap-1.5 text-xs text-white/50">
                  <Video className="w-3.5 h-3.5 text-violet-400" />
                  {videos.length} source{videos.length !== 1 ? "s" : ""} found
                </span>
                {cached && (
                  <span className="flex items-center gap-1 text-xs text-emerald-400">
                    <Zap className="w-3 h-3" />
                    Cached result
                  </span>
                )}
              </div>
            </div>
          </div>
        </div>

        {/* Video rows */}
        <div className="space-y-2">
          {videos.map((video, i) => (
            <div
              key={`${video.url}-${i}`}
              className="glass-card rounded-xl p-4 hover:border-white/15 transition-all duration-200 group"
            >
              <div className="flex items-center gap-3 flex-wrap sm:flex-nowrap">
                {/* Quality badge */}
                <span className={cn("quality-badge flex-shrink-0", getQualityClass(video.quality))}>
                  {video.quality}
                </span>

                {/* Format */}
                <div className="flex items-center gap-1.5 flex-shrink-0">
                  <span className="text-sm" title={video.format}>
                    {getFormatIcon(video.format)}
                  </span>
                  <span className="text-xs font-mono text-white/50 uppercase">
                    {video.format}
                  </span>
                </div>

                {/* Size if available */}
                {video.size && (
                  <span className="text-xs text-white/40 flex-shrink-0">{video.size}</span>
                )}

                {/* URL preview */}
                <div className="flex-1 min-w-0 hidden sm:block">
                  <p className="text-xs text-white/25 font-mono truncate">{video.url}</p>
                </div>

                {/* Actions */}
                <div className="flex items-center gap-2 ml-auto flex-shrink-0">
                  {/* Preview (only for direct video files) */}
                  {["mp4", "webm", "ogg"].includes(video.format.toLowerCase()) && (
                    <button
                      onClick={() => setPreviewVideo(video)}
                      className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg glass hover:bg-white/10 text-white/60 hover:text-white text-xs transition-all"
                      title="Preview video"
                    >
                      <Eye className="w-3.5 h-3.5" />
                      <span className="hidden sm:inline">Preview</span>
                    </button>
                  )}

                  {/* Copy URL */}
                  <button
                    onClick={() => copyUrl(video.url)}
                    className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg glass hover:bg-white/10 text-white/60 hover:text-white text-xs transition-all"
                    title="Copy link"
                  >
                    {copiedUrl === video.url ? (
                      <CheckCircle className="w-3.5 h-3.5 text-emerald-400" />
                    ) : (
                      <ExternalLink className="w-3.5 h-3.5" />
                    )}
                    <span className="hidden sm:inline">
                      {copiedUrl === video.url ? "Copied" : "Copy"}
                    </span>
                  </button>

                  {/* Download */}
                  <a
                    href={video.url}
                    download
                    target="_blank"
                    rel="noopener noreferrer"
                    className="flex items-center gap-1.5 px-4 py-1.5 rounded-lg btn-primary text-white text-xs font-medium transition-all"
                  >
                    <Download className="w-3.5 h-3.5" />
                    Download
                  </a>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Preview Modal */}
      <VideoPreviewModal
        video={previewVideo}
        title={title}
        onClose={() => setPreviewVideo(null)}
      />
    </>
  );
}
