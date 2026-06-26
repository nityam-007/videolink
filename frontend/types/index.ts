export interface VideoItem {
  quality: string;
  format: string;
  size: string;
  url: string;
  source?: string;
}

export interface ExtractResponse {
  title: string;
  thumbnail: string;
  videos: VideoItem[];
  cached: boolean;
  url: string;
}

export interface SearchHistoryItem {
  id: number;
  url: string;
  title: string | null;
  thumbnail: string | null;
  video_count: number;
  success: boolean;
  created_at: string;
}

export interface ExtractRequest {
  url: string;
}

export type ExtractionStatus = "idle" | "loading" | "success" | "error";
