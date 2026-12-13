/**
 * Centralised query key factory.
 *
 * All query keys live here so they are consistent, discoverable, and
 * easy to invalidate (e.g. `queryClient.invalidateQueries({ queryKey: reelKeys.all })`).
 *
 * Convention:
 *   <domain>.all           → ['reels']           — invalidate everything in the domain
 *   <domain>.lists()       → ['reels', 'list']   — all list variants
 *   <domain>.list(filters) → ['reels', 'list', filters]
 *   <domain>.details()     → ['reels', 'detail'] — all detail variants
 *   <domain>.detail(id)    → ['reels', 'detail', id]
 */

// ─── Reels ───────────────────────────────────────────────────────────────────

export const reelKeys = {
  all: ['reels'] as const,
  lists: () => [...reelKeys.all, 'list'] as const,
  list: (filters?: Record<string, unknown>) =>
    [...reelKeys.lists(), filters ?? {}] as const,
  details: () => [...reelKeys.all, 'detail'] as const,
  detail: (id: string) => [...reelKeys.details(), id] as const,
  llmOutput: (id: string) => [...reelKeys.all, 'llm-output', id] as const,
  metadata: (url: string) => [...reelKeys.all, 'metadata', url] as const,
} as const;

// ─── User ─────────────────────────────────────────────────────────────────────

export const userKeys = {
  all: ['user'] as const,
  profile: () => [...userKeys.all, 'profile'] as const,
} as const;

// ─── Add more domain key factories below as the app grows ────────────────────
