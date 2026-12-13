import { useFocusEffect } from "expo-router";
import * as SecureStore from "expo-secure-store";
import { useCallback, useState } from "react";
import { AccessibilityInfo, Animated, Platform } from "react-native";

const KEY = "mapping-discovery.v3";
type Progress = "new" | "shown" | "swiped";
let progress: Progress | undefined;

async function readProgress(): Promise<Progress> {
  if (progress) return progress;
  try {
    const value = Platform.OS === "web"
      ? localStorage.getItem(KEY)
      : await SecureStore.getItemAsync(KEY);
    return value === "shown" || value === "swiped" ? value : "new";
  } catch {
    return "new";
  }
}

async function remember(value: Progress) {
  progress = value;
  try {
    if (Platform.OS === "web") localStorage.setItem(KEY, value);
    else await SecureStore.setItemAsync(KEY, value);
  } catch {
    // Keep the session value when storage is unavailable.
  }
}

export function useMappingDiscovery(ready: boolean) {
  const [stage, setStage] = useState<Progress>();
  const [translateX] = useState(() => new Animated.Value(0));

  useFocusEffect(useCallback(() => {
    if (!ready) return;
    let active = true;
    void readProgress().then(value => {
      if (active) setStage(progress ?? value);
    });
    return () => { active = false; };
  }, [ready]));

  // Start only after the arrow has mounted, while the player is visible.
  useFocusEffect(useCallback(() => {
    if (stage !== "new" || progress) return;
    let active = true;
    const demo = Animated.sequence([
      Animated.timing(translateX, { toValue: -64, delay: 600, duration: 850, useNativeDriver: true }),
      Animated.timing(translateX, { toValue: 0, duration: 450, useNativeDriver: true }),
    ]);
    void AccessibilityInfo.isReduceMotionEnabled().then(reduced => {
      if (!active || reduced || progress) return;
      demo.start(({ finished }) => {
        if (active && finished && !progress) void remember("shown");
      });
    }).catch(() => {});
    return () => {
      active = false;
      demo.stop();
      translateX.setValue(0);
    };
  }, [stage, translateX]));

  const completeSwipe = useCallback(() => {
    setStage("swiped");
    void remember("swiped");
  }, []);

  return { showHint: ready && (stage === "new" || stage === "shown"), translateX, completeSwipe };
}
