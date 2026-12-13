const REEL_PATH_REGEX =
  /^\/(?:[\w.]+\/)?(?:reel|reels|p|tv)\/(?!audio(?:\/|$))([A-Za-z0-9_-]+)\/?$/i;

export function parseInstagramReelUrl(value?: string | null) {
  if (!value) return null;
  const input = value.trim();
  if (/[\s\\]/.test(input)) return null;
  try {
    const url = new URL(input);
    if (
      url.protocol !== "https:" ||
      !["instagram.com", "www.instagram.com", "m.instagram.com"].includes(url.hostname) ||
      url.username || url.password || url.port
    ) return null;
    const match = url.pathname.match(REEL_PATH_REGEX);
    if (!match) return null;
    return {
      reelId: match[1],
      url: `https://www.instagram.com${url.pathname.replace(/\/$/, "")}/`,
    };
  } catch {
    return null;
  }
}

export function extractInstagramReelId(url?: string | null): string | null {
  return parseInstagramReelUrl(url)?.reelId ?? null;
}

export const formatTime = (secs: number) => {
  const total = Number.isFinite(secs) ? Math.max(0, Math.floor(secs)) : 0;
  const m = Math.floor(total / 60);
  const s = total % 60;
  return `${m}:${s.toString().padStart(2, "0")}`;
};

export const extractUrl = (text?: string | null) =>
  text?.match(/https?:\/\/\S+/)?.[0] ?? null;
