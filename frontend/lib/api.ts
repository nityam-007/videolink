import type { ExtractResponse, SearchHistoryItem } from "@/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL
  ? `${process.env.NEXT_PUBLIC_API_URL}/api`
  : "/api";

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
    public detail?: string
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let detail = "";
    try {
      const body = await res.json();
      detail = body.detail || body.message || JSON.stringify(body);
    } catch {
      detail = res.statusText;
    }
    throw new ApiError(res.status, `API error ${res.status}`, detail);
  }
  return res.json();
}

export async function extractVideos(url: string): Promise<ExtractResponse> {
  const res = await fetch(`${API_BASE}/extract`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ url }),
  });
  return handleResponse<ExtractResponse>(res);
}

export async function getHistory(): Promise<SearchHistoryItem[]> {
  const res = await fetch(`${API_BASE}/history`);
  return handleResponse<SearchHistoryItem[]>(res);
}

export async function deleteHistoryItem(id: number): Promise<void> {
  const res = await fetch(`${API_BASE}/history/${id}`, {
    method: "DELETE",
  });
  return handleResponse<void>(res);
}

export async function getStats(): Promise<{
  total_searches: number;
  total_videos_extracted: number;
}> {
  const res = await fetch(`${API_BASE}/stats`);
  return handleResponse(res);
}
