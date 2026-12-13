import { extractInstagramReelId, extractUrl } from "@/utils/func";
import { useRootNavigationState, useRouter } from "expo-router";
import { useShareIntentContext } from "expo-share-intent";
import { useEffect, useRef } from "react";

/** Keep a share through sign-in, then open it once the protected route is ready. */
export function useReelShare(
  canOpen: boolean,
  sessionId: string | null = null,
) {
  const { isReady, hasShareIntent, shareIntent, resetShareIntent } =
    useShareIntentContext();
  const router = useRouter();
  const navigationState = useRootNavigationState();
  const navigationKey = navigationState?.key;
  const hasPlayer = navigationState?.routes.some(
    (route) => route.name === "reel-player",
  );
  const pending = useRef<{ shortcode: string; sessionId: string | null } | null>(
    null,
  );
  const capturedIntent = useRef<typeof shareIntent | null>(null);

  useEffect(() => {
    // Signed-out shares can continue through login; another account's pending share cannot.
    if (pending.current?.sessionId && pending.current.sessionId !== sessionId) {
      pending.current = null;
    }
    if (!hasShareIntent) capturedIntent.current = null;
    if (hasShareIntent && capturedIntent.current !== shareIntent) {
      capturedIntent.current = shareIntent;
      const url = shareIntent?.webUrl || extractUrl(shareIntent?.text);
      if (url) pending.current = { shortcode: extractInstagramReelId(url) ?? "", sessionId };
      // Copy first: the native intent may also be cleared when auth backgrounds the app.
      resetShareIntent();
    }

    if (!canOpen || !isReady || !navigationKey || !pending.current) return;
    const destination = {
      pathname: "/reel-player" as const,
      params: { shortcode: pending.current.shortcode },
    };
    // Reuse the player (and dismiss its mapping screen) so the keyed content
    // unmounts, cancelling the previous load and releasing its video player.
    if (hasPlayer) router.dismissTo(destination);
    else router.navigate(destination);
    pending.current = null;
  }, [
    canOpen,
    sessionId,
    isReady,
    navigationKey,
    hasPlayer,
    hasShareIntent,
    shareIntent,
    resetShareIntent,
    router,
  ]);
}
