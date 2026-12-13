import type { ProcessedReel, ReelObj } from "@/services/reels";

const record = (value: unknown): value is Record<string, unknown> =>
  typeof value === "object" && value !== null;
const finite = (value: unknown): value is number =>
  typeof value === "number" && Number.isFinite(value);
const nullableString = (value: unknown) => value === null || typeof value === "string";
export const validShortcode = (value: string) => /^[A-Za-z0-9_-]+$/.test(value);

export function validateTranslation(value: unknown): ReelObj {
  if (!record(value) || !record(value.video)) {
    throw new Error("Invalid translation response.");
  }
  if (typeof value.video.language !== "string" || !finite(value.video.duration) ||
      value.video.duration < 0 || !Array.isArray(value.segments)) {
    throw new Error("Invalid translation response.");
  }
  for (const segment of value.segments) {
    if (!record(segment) || !finite(segment.start) || !finite(segment.end) ||
        segment.start < 0 || segment.end < segment.start || !record(segment.local) ||
        typeof segment.local.script !== "string" || typeof segment.local.romanized !== "string" ||
        typeof segment.english !== "string") {
      throw new Error("Invalid translation response.");
    }
  }
  // Older reels stored their vocabulary on individual caption segments.
  const vocabulary = value.vocabulary ?? value.segments.flatMap(segment => segment.words ?? []);
  if (!Array.isArray(vocabulary) || !vocabulary.every(word =>
    record(word) && typeof word.local === "string" &&
    typeof word.romanized === "string" && typeof word.english === "string"
  )) {
    throw new Error("Invalid translation response.");
  }
  return { video: value.video, segments: value.segments, vocabulary } as ReelObj;
}

export function validateHistory(value: unknown): ProcessedReel[] {
  const reels = Array.isArray(value) ? value : record(value) && value.reels;
  if (!Array.isArray(reels) || !reels.every(reel =>
    record(reel) && typeof reel.shortcode === "string" && validShortcode(reel.shortcode) &&
    (reel.is_processed === undefined || typeof reel.is_processed === "boolean") &&
    nullableString(reel.description) && nullableString(reel.channel) &&
    (reel.like_count === null || finite(reel.like_count) && reel.like_count >= 0) &&
    typeof reel.language === "string" && nullableString(reel.thumbnail_url))) {
    throw new Error("Invalid reel history response.");
  }
  return reels as ProcessedReel[];
}
