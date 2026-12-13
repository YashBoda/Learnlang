import { api } from "@/lib/api";

export async function registerUser(signal?: AbortSignal): Promise<void> {
  await api.post<void>("/auth/register", {}, { signal });
}
