import { BackendReadyContext } from "@/context/BackendContext";
import { useAuth } from "@clerk/expo";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useContext } from "react";

import { reelKeys } from "@/lib/queryKeys";
import {
  fetchReelById,
  getAllProcessedReels,
  processPendingReel,
  processVideo,
} from "@/services/reels";

export const useProcessedReel = (
  reelId: string,
  source: string | undefined,
  enabled = true,
) => {
  const pending = source === "pending";
  const client = useQueryClient();
  const backendReady = useContext(BackendReadyContext);
  const { isLoaded, isSignedIn, userId, sessionId } = useAuth();
  const authenticated = !!(isLoaded && isSignedIn && userId && sessionId);
  return useQuery({
    queryKey: [...reelKeys.detail(reelId), userId, sessionId, pending],
    meta: { sessionId },
    queryFn: async ({ signal }) => {
      if (!authenticated) throw new Error("Sign in to load reels.");
      if (!backendReady) throw new Error("Account registration is not ready.");
      const result = pending
        ? await processPendingReel(reelId, signal)
        : await processVideo(`https://www.instagram.com/reel/${reelId}/`, reelId, signal);
      if (!signal.aborted)
        void client.invalidateQueries({
          queryKey: [...reelKeys.lists(), userId, sessionId],
        });
      return result;
    },
    enabled: enabled && authenticated && backendReady && !!reelId,
    staleTime: Infinity,
    gcTime: pending ? 0 : undefined,
    retry: false, // you have your own retry UI
  });
};

export function useReelHistory() {
  const backendReady = useContext(BackendReadyContext);
  const { isLoaded, isSignedIn, userId, sessionId } = useAuth();
  const authenticated = !!(isLoaded && isSignedIn && userId && sessionId);
  return useQuery({
    queryKey: [...reelKeys.lists(), userId, sessionId],
    meta: { sessionId },
    queryFn: async ({ signal }) => {
      if (!authenticated) throw new Error("Sign in to load reels.");
      if (!backendReady) throw new Error("Account registration is not ready.");
      return getAllProcessedReels(signal);
    },
    enabled: authenticated && backendReady,
    staleTime: 30_000,
  });
}

export function useFetchReelById(reelId?: string | null) {
  const backendReady = useContext(BackendReadyContext);
  const { isLoaded, isSignedIn, userId, sessionId } = useAuth();
  const authenticated = !!(isLoaded && isSignedIn && userId && sessionId);
  return useQuery<string>({
    queryKey: [...reelKeys.metadata(reelId ?? ""), userId, sessionId],
    meta: { sessionId },
    queryFn: async ({ signal }) => {
      if (!authenticated) throw new Error("Sign in to load reels.");
      if (!backendReady) throw new Error("Account registration is not ready.");
      console.log("[useFetchReelById] ▶ Calling fetchReelById", { reelId });
      const result = await fetchReelById(reelId!, signal);
      console.log(
        "[useFetchReelById] ✅ Response:",
        JSON.stringify(result, null, 2),
      );
      return result;
    },
    enabled: authenticated && backendReady && Boolean(reelId),
  });
}
