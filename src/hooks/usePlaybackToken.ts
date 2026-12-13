import { useEffect, useState } from "react";

type GetToken = (options: {
  template: string;
  skipCache: boolean;
}) => Promise<string | null>;
type TokenResult = {
  reelId: string;
  attempt: number;
  token: string | null;
  failed: boolean;
};

export function usePlaybackToken(
  enabled: boolean,
  reelId: string,
  attempt: number,
  getToken: GetToken,
) {
  const [result, setResult] = useState<TokenResult | null>(null);

  useEffect(() => {
    if (!enabled || !reelId) return;
    let cancelled = false;
    Promise.resolve()
      .then(() => getToken({ template: "learnlang_JWT", skipCache: attempt > 0 }))
      .then((token) => {
        if (!cancelled) setResult({ reelId, attempt, token, failed: !token });
      })
      .catch(() => {
        if (!cancelled) setResult({ reelId, attempt, token: null, failed: true });
      });
    return () => {
      cancelled = true;
    };
  }, [enabled, reelId, attempt, getToken]);

  // Hide the previous attempt immediately, before the next token request resolves.
  const current =
    enabled && result?.reelId === reelId && result.attempt === attempt
      ? result
      : null;
  return { token: current?.token ?? null, failed: current?.failed ?? false };
}
