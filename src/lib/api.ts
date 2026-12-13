/**
 * Axios-based HTTP client — the single network boundary for the app.
 *
 * Token refresh strategy
 * ───────────────────────
 * Clerk JWTs expire every 60 s. AuthProvider registers Clerk's `getToken`
 * via `setTokenProvider`. Two interceptors work together:
 *
 *  1. Request interceptor  — attaches a fresh token before every request.
 *  2. Response interceptor — on 401, force-refreshes the token (skipCache)
 *     and retries the original request exactly once. A `_retried` flag on
 *     the config prevents infinite retry loops.
 *
 * Test isolation
 * ──────────────
 * Call `resetTokenProvider()` in afterEach / beforeEach to clear the
 * module-level token reference between tests.
 */

import {
  create,
  type AxiosRequestConfig,
  type InternalAxiosRequestConfig,
  isAxiosError,
} from "axios";

export const BASE_URL = (process.env.EXPO_PUBLIC_API_BASE_URL ?? "").replace(
  /\/$/,
  "",
);

// ─── Token provider ───────────────────────────────────────────────────────────

// Wrapped in an object so tests can safely wipe it without module re-import.
const tokenStore: {
  getToken:
    | ((options?: {
        skipCache?: boolean;
        template?: string;
      }) => Promise<string | null>)
    | null;
} = {
  getToken: null,
};

/** Register Clerk's getToken. Called once from AuthProvider. */
export function setTokenProvider(
  fn: (options?: {
    skipCache?: boolean;
    template?: string;
  }) => Promise<string | null>,
) {
  tokenStore.getToken = fn;
}

/** Clear the token provider — use in test afterEach to prevent state leaks. */
export function resetTokenProvider() {
  tokenStore.getToken = null;
}

// ─── Axios instance ───────────────────────────────────────────────────────────

export const axiosInstance = create({
  baseURL: BASE_URL,
  headers: { "Content-Type": "application/json" },
  timeout: 60_000, // 60 s — video processing endpoints can be slow
});

// Extend config type to carry our retry flag.
interface RetryableConfig extends InternalAxiosRequestConfig {
  _retried?: boolean;
}

// ─── Request interceptor — attach a fresh token before every request ──────────

axiosInstance.interceptors.request.use(async (config) => {
  if (tokenStore.getToken) {
    const token = await tokenStore.getToken({ template: "learnlang_JWT" });
    if (token) config.headers.Authorization = `Bearer ${token}`;
  }
  if (__DEV__ && config.url === "/videos/processed-reels") {
    console.log("[Reel history API] request", JSON.stringify({
      method: config.method?.toUpperCase(),
      url: axiosInstance.getUri(config),
      baseURL: config.baseURL,
      tokenProviderRegistered: !!tokenStore.getToken,
      authorizationAttached: !!config.headers.Authorization,
    }, null, 2));
  }
  return config;
});

// ─── Response interceptor — retry once with a force-refreshed token on 401 ───

axiosInstance.interceptors.response.use(
  (response) => {
    if (__DEV__ && response.config.url === "/videos/processed-reels") {
      console.log("[Reel history API] response", JSON.stringify({
        url: axiosInstance.getUri(response.config),
        status: response.status,
        contentType: response.headers["content-type"],
        body: response.data,
      }, null, 2));
    }
    return response;
  },
  async (error) => {
    const config = isAxiosError(error) ? error.config as RetryableConfig | undefined : undefined;

    // Capture the server's explanation before normaliseError discards the body.
    if (__DEV__ && isAxiosError(error) && config?.url === "/videos/processed-reels") {
      console.log("[Reel history API] failure", JSON.stringify({
        method: config.method?.toUpperCase(),
        url: axiosInstance.getUri(config),
        authorizationAttached: !!config.headers.Authorization,
        status: error.response?.status,
        code: error.code,
        message: error.message,
        contentType: error.response?.headers["content-type"],
        body: error.response?.data,
      }, null, 2));
    }

    // Only retry on 401, only once, and only when we have a token provider.
    if (
      isAxiosError(error) &&
      error.response?.status === 401 &&
      config &&
      !config._retried &&
      tokenStore.getToken
    ) {
      config._retried = true;

      // skipCache forces Clerk to issue a brand-new token (ignores the cached one).
      const freshToken = await tokenStore.getToken({
        skipCache: true,
        template: "learnlang_JWT",
      });
      if (freshToken) {
        config.headers.Authorization = `Bearer ${freshToken}`;
        return axiosInstance(config); // retry original request with new token
      }
    }

    return Promise.reject(error);
  },
);

// ─── Error type ───────────────────────────────────────────────────────────────

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    public readonly statusText: string,
    message: string,
    public readonly apiMessage?: unknown,
    public readonly responseData?: unknown,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

// ─── Error normaliser ─────────────────────────────────────────────────────────

function normaliseError(error: unknown): never {
  if (isAxiosError(error) && error.response) {
    const { status, statusText, data } = error.response;
    const apiMessage =
      (typeof data?.detail?.message === "string" ? data.detail.message.trim() : "") ||
      (typeof data?.message === "string" ? data.message.trim() : "");
    const message = apiMessage || statusText || "Unknown error";
    throw new ApiError(status, statusText ?? "", message, apiMessage, data);
  }
  // Network / timeout / cancel errors — rethrow as-is
  throw error;
}

// ─── Shared options type ──────────────────────────────────────────────────────

type RequestOptions = Omit<AxiosRequestConfig, "url" | "method" | "data">;

// ─── API client ───────────────────────────────────────────────────────────────

export const api = {
  async get<T>(path: string, options: RequestOptions = {}): Promise<T> {
    try {
      const { data } = await axiosInstance.get<T>(path, options);
      return data;
    } catch (error) {
      normaliseError(error);
    }
  },

  async post<T>(
    path: string,
    body: unknown,
    options: RequestOptions = {},
  ): Promise<T> {
    try {
      const { data } = await axiosInstance.post<T>(path, body, options);
      return data;
    } catch (error) {
      normaliseError(error);
    }
  },

  async put<T>(
    path: string,
    body: unknown,
    options: RequestOptions = {},
  ): Promise<T> {
    try {
      const { data } = await axiosInstance.put<T>(path, body, options);
      return data;
    } catch (error) {
      normaliseError(error);
    }
  },

  async patch<T>(
    path: string,
    body: unknown,
    options: RequestOptions = {},
  ): Promise<T> {
    try {
      const { data } = await axiosInstance.patch<T>(path, body, options);
      return data;
    } catch (error) {
      normaliseError(error);
    }
  },

  async delete<T>(path: string, options: RequestOptions = {}): Promise<T> {
    try {
      const { data } = await axiosInstance.delete<T>(path, options);
      return data;
    } catch (error) {
      normaliseError(error);
    }
  },
};
