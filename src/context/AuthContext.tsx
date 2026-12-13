import { useSessionCache } from "@/hooks/useSessionCache";
import { resetTokenProvider, setTokenProvider } from "@/lib/api";
import { ClerkProvider, useAuth, useClerk, useUser } from "@clerk/expo";
import { tokenCache } from "@clerk/expo/token-cache";
import { useRouter } from "expo-router";
import {
  ReactNode,
  createContext,
  useCallback,
  useContext,
  useEffect,
  useLayoutEffect,
} from "react";

export interface AuthContextValue {
  isLoaded: boolean;
  isSignedIn: boolean;
  userId: string | null;
  user: any;
  signOut: () => Promise<void>;
  navigateToSignIn: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

interface AuthProviderProps {
  children: ReactNode;
}

export function AuthProvider({ children }: AuthProviderProps) {
  const { isLoaded, isSignedIn, userId, sessionId, getToken } = useAuth();
  const { user } = useUser();
  const { signOut: clerkSignOut } = useClerk();
  const router = useRouter();
  useSessionCache(isLoaded, isSignedIn ? (sessionId ?? null) : null);
  // Wire Clerk's getToken into the axios interceptor so every API request
  // automatically gets a fresh token (Clerk tokens expire every 60 s).
  useLayoutEffect(() => {
    setTokenProvider(getToken);
    const printToken = async () => {
      try {
        const token = await getToken({
          template: "learnlang_JWT",
        });

        console.log("Clerk JWT Token:", token);
      } catch (error) {
        console.error("Failed to get Clerk token:", error);
      }
    };

    if (isLoaded && isSignedIn) {
      printToken();
    }

    return resetTokenProvider;
  }, [getToken]);

  const navigateToSignIn = useCallback(() => {
    router.replace("/(auth)/login");
  }, [router]);

  const signOut = useCallback(async () => {
    // Let callers display failures; navigation follows confirmed Clerk state.
    await clerkSignOut();
  }, [clerkSignOut]);

  return (
    <AuthContext.Provider
      value={{
        isLoaded,
        isSignedIn: isSignedIn ?? false,
        userId: userId ?? null,
        user,
        signOut,
        navigateToSignIn,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuthContext() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuthContext must be used within an AuthProvider");
  }
  return context;
}

/**
 * Guard component for protected screens. Renders nothing while Clerk's
 * auth state is loading, then redirects unsigned-in users to the sign-in
 * screen. Signed-in users render their children inside a Slot so tabs keep
 * working.
 */
export function RequireAuth({ children }: { children: ReactNode }) {
  const { isLoaded, isSignedIn, navigateToSignIn } = useAuthContext();

  useEffect(() => {
    if (isLoaded && !isSignedIn) {
      navigateToSignIn();
    }
  }, [isLoaded, isSignedIn, navigateToSignIn]);

  if (!isLoaded || !isSignedIn) {
    return null;
  }

  return <>{children}</>;
}

/**
 * ClerkProvider wrapper. The publishable key is read from the public env
 * var (exposed by Expo via process.env.EXPO_PUBLIC_*).
 */
export function AuthWrapper({ children }: { children: ReactNode }) {
  const publishableKey = process.env.EXPO_PUBLIC_CLERK_PUBLISHABLE_KEY;

  if (!publishableKey) {
    throw new Error(
      "EXPO_PUBLIC_CLERK_PUBLISHABLE_KEY is not defined. Add it to .env.",
    );
  }

  return (
    <ClerkProvider publishableKey={publishableKey} tokenCache={tokenCache}>
      <AuthProvider>{children}</AuthProvider>
    </ClerkProvider>
  );
}
