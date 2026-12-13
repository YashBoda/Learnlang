import { Colors } from "@/constants/theme";
import { AuthWrapper, useAuthContext } from "@/context/AuthContext";
import { BackendReadyContext } from "@/context/BackendContext";
import { useBackendRegistration } from "@/hooks/useBackendRegistration";
import { useReelShare } from "@/hooks/useReelShare";
import { queryClient } from "@/lib/queryClient";
import { useAuth, useClerk } from "@clerk/expo";
import { QueryClientProvider } from "@tanstack/react-query";
import { Stack } from "expo-router";
import { ShareIntentProvider, useShareIntentContext } from "expo-share-intent";
import { useEffect } from "react";
import { ActivityIndicator, Alert, StyleSheet, View } from "react-native";
import { GestureHandlerRootView } from "react-native-gesture-handler";
import { SafeAreaProvider } from "react-native-safe-area-context";

function RootLayoutNav() {
  const { isReady } = useShareIntentContext();
  const { isLoaded, isSignedIn, sessionId } = useAuth();
  const { client } = useClerk();
  const { signOut } = useAuthContext();
  const ready = isReady && isLoaded;
  const { registered, failed, retry } = useBackendRegistration(
    ready && !!isSignedIn,
    sessionId ?? null,
    client?.signUp.createdSessionId ?? null,
    isLoaded,
    client?.signIn.createdSessionId ?? null,
  );

  useReelShare(registered, sessionId ?? null);

  useEffect(() => {
    if (!failed) return;

    async function handleLogout() {
      try {
        await signOut();
      } catch {
        Alert.alert(
          "Log out failed",
          "You are still signed in. Please try again.",
          [{ text: "OK", style: "default", onPress: showConnectionAlert }],
          { cancelable: false },
        );
      }
    }

    function showConnectionAlert() {
      Alert.alert(
        "Could not connect",
        "We could not finish connecting your account. Check your connection and retry, or log out to use another account.",
        [
          { text: "Log out", style: "destructive", onPress: handleLogout },
          { text: "Retry", style: "default", onPress: retry },
        ],
        { cancelable: false },
      );
    }

    showConnectionAlert();
  }, [failed, retry, signOut]);

  return (
    <View style={{ flex: 1 }}>
      <BackendReadyContext.Provider value={registered}>
        <Stack key={sessionId ?? "signed-out"} screenOptions={{ headerShown: false }}>
          <Stack.Protected guard={!registered}>
            <Stack.Screen name="(auth)" />
          </Stack.Protected>
          <Stack.Protected guard={registered}>
            <Stack.Screen name="(tabs)" />
            <Stack.Screen name="reel-player" options={{ gestureEnabled: false }} />
            <Stack.Screen name="language-mapping" />
          </Stack.Protected>
        </Stack>
      </BackendReadyContext.Provider>
      {(!ready || (isSignedIn && !registered)) && (
        <View
          style={[
            StyleSheet.absoluteFill,
            {
              alignItems: "center",
              justifyContent: "center",
              backgroundColor: Colors.background,
            },
          ]}
        >
          <ActivityIndicator size="large" color={Colors.primary} />
        </View>
      )}
    </View>
  );
}

export default function RootLayout() {
  return (
    <GestureHandlerRootView style={{ flex: 1 }}>
      <SafeAreaProvider>
        <QueryClientProvider client={queryClient}>
          <ShareIntentProvider>
            <AuthWrapper>
              <RootLayoutNav />
            </AuthWrapper>
          </ShareIntentProvider>
        </QueryClientProvider>
      </SafeAreaProvider>
    </GestureHandlerRootView>
  );
}
