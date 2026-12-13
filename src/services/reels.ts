import { api } from "@/lib/api";
import { parseInstagramReelUrl } from "@/utils/func";
import {
  validateHistory,
  validateTranslation,
  validShortcode,
} from "@/utils/reelValidation";

export type ReelWord = {
  local: string;
  romanized: string;
  english: string;
};

export type ReelSegment = {
  start: number;
  end: number;
  local: {
    script: string;
    romanized: string;
  };
  english: string;
};

export type ReelVideo = {
  language: string;
  duration: number;
};

export type ReelObj = {
  video: ReelVideo;
  segments: ReelSegment[];
  vocabulary: ReelWord[];
};

export type ProcessedReel = {
  shortcode: string;
  is_processed?: boolean;
  description: string | null;
  channel: string | null;
  like_count: number | null;
  duration?: number | null;
  language: string;
  thumbnail_url: string | null;
};

export async function processVideo(
  url: string,
  reelId: string,
  signal?: AbortSignal,
): Promise<ReelObj> {
  const parsed = parseInstagramReelUrl(url);
  if (!parsed || parsed.reelId !== reelId)
    throw new Error("Invalid Instagram reel link.");
  return validateTranslation(
    await api.post<unknown>(
      `/translations/llm-approach`,
      { url: parsed.url },
      { signal },
    ),
  );
}

export async function processPendingReel(shortcode: string, signal?: AbortSignal) {
  if (!validShortcode(shortcode)) throw new Error("Invalid reel ID.");
  const result = await api.post<unknown>(
    "/translations/process-pending",
    { shortcode },
    { signal },
  );
  return result && typeof result === "object" && "segments" in result
    ? validateTranslation(result)
    : fetchReelLlmOutput(shortcode, signal);
}

export async function fetchReelLlmOutput(
  reelId: string,
  signal?: AbortSignal,
): Promise<ReelObj> {
  if (!validShortcode(reelId)) throw new Error("Invalid reel ID.");
  return validateTranslation(
    await api.get<unknown>(`/videos/llm-output/${reelId}`, { signal }),
  );
}

export async function fetchReelById(
  reelId: string,
  signal?: AbortSignal,
): Promise<string> {
  if (!validShortcode(reelId)) throw new Error("Invalid reel ID.");
  return api.get<string>(`/videos/${reelId}.mp4`, { signal });
}

export type ReelVideoSource = {
  uri: string;
  headers: { Authorization: string };
};

/**
 * Builds the AVPlaybackSource-compatible object for streaming a processed reel.
 * Returns null when any required piece is missing so the caller can gate on it.
 */
export function getReelVideoSource(
  isSuccess: boolean,
  reelId: string,
  authToken: string | null,
): ReelVideoSource | null {
  if (!isSuccess || !validShortcode(reelId) || !authToken) return null;
  return {
    uri: `${(process.env.EXPO_PUBLIC_API_BASE_URL ?? "").replace(/\/+$/, "")}/videos/${reelId}.mp4`,
    headers: { Authorization: `Bearer ${authToken}` },
  };
}

export async function getAllProcessedReels(
  signal?: AbortSignal,
): Promise<ProcessedReel[]> {
  const res = await api.get<unknown>(`/videos/processed-reels`, { signal });
  return validateHistory(res);
}

export async function submitReelFeedback(
  shortcode: string,
  feedback: string,
): Promise<void> {
  if (!validShortcode(shortcode)) throw new Error("Invalid reel ID.");
  const comment = feedback.trim();
  if (!comment) throw new Error("Feedback cannot be empty.");
  await api.post<void>(`/reviews/reels/${shortcode}`, { comment });
}
