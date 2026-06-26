import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function getQualityClass(quality: string): string {
  const q = quality.toLowerCase();
  if (q.includes("2160") || q.includes("4k")) return "quality-4k";
  if (q.includes("1080")) return "quality-1080p";
  if (q.includes("720")) return "quality-720p";
  return "quality-other";
}

export function formatUrl(url: string, maxLength = 50): string {
  try {
    const parsed = new URL(url);
    const display = `${parsed.hostname}${parsed.pathname}`;
    if (display.length <= maxLength) return display;
    return display.slice(0, maxLength - 3) + "...";
  } catch {
    return url.slice(0, maxLength);
  }
}

export function getFormatIcon(format: string): string {
  const fmt = format.toLowerCase();
  if (fmt === "hls" || fmt === "m3u8") return "📡";
  if (fmt === "dash" || fmt === "mpd") return "📊";
  if (fmt === "mp4") return "🎬";
  if (fmt === "webm") return "🌐";
  return "🎥";
}

export function getDomain(url: string): string {
  try {
    return new URL(url).hostname.replace("www.", "");
  } catch {
    return url;
  }
}

export function timeAgo(dateStr: string): string {
  const date = new Date(dateStr);
  const now = new Date();
  const diff = Math.floor((now.getTime() - date.getTime()) / 1000);

  if (diff < 60) return "just now";
  if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
  return `${Math.floor(diff / 86400)}d ago`;
}

export function isValidUrl(url: string): boolean {
  try {
    const parsed = new URL(url.startsWith("http") ? url : `https://${url}`);
    return parsed.protocol === "https:" || parsed.protocol === "http:";
  } catch {
    return false;
  }
}
