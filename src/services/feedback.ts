import { api } from "@/lib/api";

export async function submitAppFeedback(feedback: string): Promise<void> {
  const comment = feedback.trim();
  if (!comment) throw new Error("Feedback cannot be empty.");
  await api.post<void>("/reviews/app", { comment });
}
