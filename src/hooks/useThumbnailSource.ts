import { useAuth } from "@clerk/expo";
import { useEffect, useState } from "react";
import type { ImageSource } from "expo-image";

type ThumbnailSource = {
  uri: string;
  sessionId: string;
  source: ImageSource;
};

export function useThumbnailSource(uri: string | null) {
  const { isLoaded, isSignedIn, sessionId, getToken } = useAuth();
  const enabled = !!(isLoaded && isSignedIn && sessionId && uri);
  const [result, setResult] = useState<ThumbnailSource | null>(null);

  useEffect(() => {
    if (!enabled || !uri || !sessionId) return;
    let cancelled = false;

    async function loadSource() {
      try {
        // Let Clerk reuse a valid cached token instead of forcing a refresh per card.
        const token = await getToken({ template: "learnlang_JWT" });
        if (!cancelled) {
          setResult(token ? {
            uri: uri!,
            sessionId: sessionId!,
            source: {
              uri: uri!,
              headers: { Authorization: `Bearer ${token}` },
              cacheKey: `${sessionId}:${uri}`,
            },
          } : null);
        }
      } catch {
        if (!cancelled) setResult(null);
      }
    }

    void loadSource();
    return () => { cancelled = true; };
  }, [enabled, uri, sessionId, getToken]);

  // Never reuse a source belonging to another image or signed-in session.
  return enabled && result?.uri === uri && result.sessionId === sessionId
    ? result.source
    : null;
}
