import { registerUser } from "@/services/auth";
import { useCallback, useEffect, useRef, useState } from "react";

export function useBackendRegistration(
  enabled: boolean,
  sessionId: string | null,
  signUpSessionId: string | null,
  isAuthLoaded: boolean,
  signInSessionId: string | null,
) {
  const initialSession = useRef<string | null | undefined>(undefined);
  const registeredSession = useRef<string | null>(null);
  const pendingSession = useRef<string | null>(null);
  const [attempt, setAttempt] = useState(0);
  const retry = useCallback(() => setAttempt((value) => value + 1), []);
  const [result, setResult] = useState<{
    sessionId: string;
    attempt: number;
    failed: boolean;
  } | null>(null);

  useEffect(() => {
    if (!isAuthLoaded) return;
    // A restored session must never repeat registration, even if Clerk still
    // retains the completed sign-up resource that originally created it.
    if (initialSession.current === undefined)
      initialSession.current = sessionId;
    if (!enabled || !sessionId) return;
    if (
      sessionId === initialSession.current ||
      sessionId === registeredSession.current ||
      (sessionId !== pendingSession.current &&
        sessionId !== signUpSessionId &&
        sessionId === signInSessionId)
    ) {
      setResult({ sessionId, attempt, failed: false });
      return;
    }
    // Native AuthView may sync a session without a completed JS sign-up
    // resource. Missing sign-up data is not proof of a returning user.
    // Once required, registration must succeed even if auth resources change.
    pendingSession.current = sessionId;
    const controller = new AbortController();
    registerUser(controller.signal)
      .then(() => {
        if (!controller.signal.aborted) {
          registeredSession.current = sessionId;
          setResult({ sessionId, attempt, failed: false });
        }
      })
      .catch((error) => {
        if (controller.signal.aborted) return;
        console.log("RootLayoutNav: /auth/register failed", error);
        setResult({ sessionId, attempt, failed: true });
      });
    return () => controller.abort();
  }, [enabled, sessionId, signUpSessionId, signInSessionId, isAuthLoaded, attempt]);

  const current =
    enabled && result?.sessionId === sessionId && result.attempt === attempt
      ? result
      : null;
  return {
    registered: !!current && !current.failed,
    failed: !!current?.failed,
    retry,
  };
}
