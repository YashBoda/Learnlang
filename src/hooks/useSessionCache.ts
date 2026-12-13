import { useQueryClient } from "@tanstack/react-query";
import { useLayoutEffect, useRef } from "react";

/** Also handles expiry and account switches that bypass the Settings logout button. */
export function useSessionCache(isLoaded: boolean, sessionId: string | null) {
  const client = useQueryClient();
  const previousSession = useRef<string | null | undefined>(undefined);

  useLayoutEffect(() => {
    if (!isLoaded || previousSession.current === sessionId) return;
    // A child may already have created its new-session query during render.
    // Remove old/unscoped queries without detaching the new observer from its cache.
    client.removeQueries({
      predicate: (query) => !sessionId || query.meta?.sessionId !== sessionId,
    });
    client.getMutationCache().clear();
    previousSession.current = sessionId;
  }, [client, isLoaded, sessionId]);
}
