"use client";

import { useState, useEffect } from "react";
import { Clock, Trash2, Video, ExternalLink } from "lucide-react";
import { getHistory, deleteHistoryItem } from "@/lib/api";
import { getDomain, timeAgo } from "@/lib/utils";
import type { SearchHistoryItem } from "@/types";

interface RecentSearchesProps {
  onSelect: (url: string) => void;
  refreshKey?: number;
}

export function RecentSearches({ onSelect, refreshKey }: RecentSearchesProps) {
  const [history, setHistory] = useState<SearchHistoryItem[]>([]);
  const [loading, setLoading] = useState(true);

  const loadHistory = async () => {
    try {
      const data = await getHistory();
      setHistory(data);
    } catch {
      // History is optional - fail silently
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadHistory();
  }, [refreshKey]);

  const handleDelete = async (e: React.MouseEvent, id: number) => {
    e.stopPropagation();
    try {
      await deleteHistoryItem(id);
      setHistory((prev) => prev.filter((item) => item.id !== id));
    } catch {
      // Fail silently
    }
  };

  if (loading) {
    return (
      <div className="space-y-2">
        {[1, 2, 3].map((i) => (
          <div key={i} className="skeleton h-14 rounded-xl" />
        ))}
      </div>
    );
  }

  if (history.length === 0) {
    return (
      <div className="text-center py-8 text-white/20">
        <Clock className="w-8 h-8 mx-auto mb-2 opacity-50" />
        <p className="text-sm">Your recent extractions will appear here</p>
      </div>
    );
  }

  return (
    <div className="space-y-2">
      {history.map((item) => (
        <button
          key={item.id}
          onClick={() => onSelect(item.url)}
          className="w-full glass-card rounded-xl p-3.5 text-left hover:border-white/15 hover:bg-white/[0.06] transition-all group"
        >
          <div className="flex items-center gap-3">
            {/* Thumbnail */}
            {item.thumbnail ? (
              <div
                className="w-12 h-9 flex-shrink-0 rounded-lg bg-cover bg-center bg-white/5"
                style={{ backgroundImage: `url(${item.thumbnail})` }}
              />
            ) : (
              <div className="w-12 h-9 flex-shrink-0 rounded-lg bg-white/5 flex items-center justify-center">
                <Video className="w-4 h-4 text-white/20" />
              </div>
            )}

            {/* Info */}
            <div className="flex-1 min-w-0">
              <p className="text-white/80 text-sm font-medium truncate">
                {item.title || getDomain(item.url)}
              </p>
              <div className="flex items-center gap-2 mt-0.5">
                <span className="text-white/30 text-xs truncate">{getDomain(item.url)}</span>
                <span className="text-white/20 text-xs">·</span>
                <span className="text-white/30 text-xs flex-shrink-0">{timeAgo(item.created_at)}</span>
                {item.video_count > 0 && (
                  <>
                    <span className="text-white/20 text-xs">·</span>
                    <span className="text-violet-400/60 text-xs flex-shrink-0">
                      {item.video_count} video{item.video_count !== 1 ? "s" : ""}
                    </span>
                  </>
                )}
              </div>
            </div>

            {/* Actions */}
            <div className="flex items-center gap-1 opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0">
              <a
                href={item.url}
                target="_blank"
                rel="noopener noreferrer"
                onClick={(e) => e.stopPropagation()}
                className="p-1.5 rounded-lg hover:bg-white/10 text-white/30 hover:text-white/60 transition-colors"
                title="Open original page"
              >
                <ExternalLink className="w-3.5 h-3.5" />
              </a>
              <button
                onClick={(e) => handleDelete(e, item.id)}
                className="p-1.5 rounded-lg hover:bg-red-500/20 text-white/30 hover:text-red-400 transition-colors"
                title="Remove from history"
              >
                <Trash2 className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </button>
      ))}
    </div>
  );
}
