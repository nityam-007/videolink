"use client";

import { useEffect, useRef } from "react";
import { X, ExternalLink, Download } from "lucide-react";
import { cn, getQualityClass } from "@/lib/utils";
import type { VideoItem } from "@/types";

interface VideoPreviewModalProps {
  video: VideoItem | null;
  title: string;
  onClose: () => void;
}

export function VideoPreviewModal({ video, title, onClose }: VideoPreviewModalProps) {
  const videoRef = useRef<HTMLVideoElement>(null);

  useEffect(() => {
    if (video) {
      document.body.style.overflow = "hidden";
      // ESC to close
      const onKey = (e: KeyboardEvent) => {
        if (e.key === "Escape") onClose();
      };
      window.addEventListener("keydown", onKey);
      return () => {
        document.body.style.overflow = "";
        window.removeEventListener("keydown", onKey);
      };
    }
  }, [video, onClose]);

  if (!video) return null;

  const canPreview = ["mp4", "webm", "ogg"].includes(video.format.toLowerCase());

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4"
      onClick={(e) => e.target === e.currentTarget && onClose()}
    >
      {/* Backdrop */}
      <div className="absolute inset-0 bg-black/80 backdrop-blur-sm animate-fade-in" />

      {/* Modal */}
      <div className="relative w-full max-w-3xl glass-card rounded-2xl overflow-hidden animate-slide-up">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-white/10">
          <div className="flex items-center gap-3 min-w-0">
            <span className={cn("quality-badge flex-shrink-0", getQualityClass(video.quality))}>
              {video.quality}
            </span>
            <span className="text-white/50 text-xs uppercase tracking-wider font-mono flex-shrink-0">
              {video.format}
            </span>
            <p className="text-white/70 text-sm truncate">{title || "Video Preview"}</p>
          </div>
          <button
            onClick={onClose}
            className="flex-shrink-0 p-2 rounded-lg hover:bg-white/10 text-white/50 hover:text-white transition-colors ml-2"
            aria-label="Close preview"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Video Player */}
        <div className="relative bg-black aspect-video">
          {canPreview ? (
            <video
              ref={videoRef}
              src={video.url}
              controls
              autoPlay
              className="w-full h-full"
              onError={() => {
                // If direct embed fails, show a message
              }}
            >
              Your browser does not support this video format.
            </video>
          ) : (
            <div className="absolute inset-0 flex flex-col items-center justify-center gap-4 text-white/40">
              <div className="text-6xl">📡</div>
              <p className="text-sm text-center max-w-xs">
                {video.format.toUpperCase()} streams cannot be previewed directly.
                <br />
                Open the URL in a compatible player.
              </p>
            </div>
          )}
        </div>

        {/* Footer actions */}
        <div className="p-4 border-t border-white/10 flex flex-col sm:flex-row gap-3">
          <a
            href={video.url}
            download
            className="flex-1 flex items-center justify-center gap-2 py-2.5 px-4 btn-primary rounded-xl text-white text-sm font-medium"
          >
            <Download className="w-4 h-4" />
            Download {video.quality}
          </a>
          <a
            href={video.url}
            target="_blank"
            rel="noopener noreferrer"
            className="flex-1 flex items-center justify-center gap-2 py-2.5 px-4 glass rounded-xl text-white/70 hover:text-white text-sm font-medium transition-colors"
          >
            <ExternalLink className="w-4 h-4" />
            Open in Browser
          </a>
        </div>
      </div>
    </div>
  );
}
