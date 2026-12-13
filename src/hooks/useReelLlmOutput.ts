import { BackendReadyContext } from "@/context/BackendContext";
import { reelKeys } from "@/lib/queryKeys";
import { fetchReelLlmOutput } from "@/services/reels";
import { useAuth } from "@clerk/expo";
import { useQuery } from "@tanstack/react-query";
import { useContext } from "react";

export function useReelLlmOutput(reelId: string, enabled = true) {
  const backendReady = useContext(BackendReadyContext);
  const { isLoaded, isSignedIn, userId, sessionId } = useAuth();
  const authenticated = !!(isLoaded && isSignedIn && userId && sessionId);

  return useQuery({
    queryKey: [...reelKeys.llmOutput(reelId), userId, sessionId],
    meta: { sessionId },
    queryFn: async ({ signal }) => {
      if (!authenticated) throw new Error("Sign in to load reels.");
      if (!backendReady) throw new Error("Account registration is not ready.");
      return fetchReelLlmOutput(reelId, signal);
    },
    enabled: enabled && authenticated && backendReady && !!reelId,
    staleTime: Infinity,
    retry: false,
  });
}
