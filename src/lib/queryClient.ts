import { QueryClient } from "@tanstack/react-query";

/**
 * Global QueryClient instance — created once and shared via QueryClientProvider.
 *
 * Defaults chosen for a mobile app:
 * - staleTime: 5 min  → data is fresh for 5 minutes before a background refetch
 * - gcTime:    10 min → unused cache entries are garbage-collected after 10 minutes
 * - retry:     2      → retry failed requests twice before surfacing an error
 * - refetchOnWindowFocus: false → no focus-refetch (not meaningful on mobile)
 */
export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 5, // 5 minutes
      gcTime: 1000 * 60 * 10, // 10 minutes
      retry: 2,
      retryDelay: (attempt) => Math.min(1000 * 2 ** attempt, 30_000),
      refetchOnWindowFocus: false,
    },
    mutations: {
      retry: 2, // mutations should fail fast
    },
  },
});
