import { Colors, Spacing } from "@/constants/theme";
import { useMappingDiscovery } from "@/hooks/useMappingDiscovery";
import { ReelObj } from "@/services/reels";
import { Ionicons } from "@expo/vector-icons";
import { useFocusEffect } from "expo-router";
import { useVideoPlayer, VideoSource, VideoView } from "expo-video";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Animated, Pressable, StyleSheet, Text, View } from "react-native";
import { Gesture, GestureDetector } from "react-native-gesture-handler";
import { useSafeAreaInsets } from "react-native-safe-area-context";
import CaptionLayer from "../captionLayer";
import ProgressBar from "../progressBar";
import styles from "./styles";

/** Vertical space between the controls bar and the captions. */
const CAPTION_GAP = Spacing.space12;

export type CaptionMode = "all" | "local" | "romanized" | "english" | "off";

const CAPTION_MODES: CaptionMode[] = [
  "all",
  "local",
  "romanized",
  "english",
  "off",
];

const MODE_LABEL: Record<CaptionMode, string> = {
  all: "CC: All",
  local: "CC: Native",
  romanized: "CC: Roman",
  english: "CC: English",
  off: "CC: Off",
};

type ReelPlayerProps = {
  reel_uri: VideoSource | string;
  captionObj?: ReelObj | null;
  onError?: () => void;
  onOpenMapping?: () => void;
};

function ReelPlayer({
  reel_uri,
  captionObj,
  onError,
  onOpenMapping,
}: ReelPlayerProps) {
  const insets = useSafeAreaInsets();
  const segments = captionObj?.segments;
  const player = useVideoPlayer(reel_uri, (p) => {
    p.loop = true;
    // Emit timeUpdate every 100ms so captions/progress stay in sync.
    p.timeUpdateEventInterval = 0.1;
    // Playback belongs to the focus effect, never background initialization.
  });
  const [captionMode, setCaptionMode] = useState<CaptionMode>("all");
  const [controlsHeight, setControlsHeight] = useState(0);
  const [playing, setPlaying] = useState(player.playing);
  const resumeOnFocus = useRef(true);
  const openingMapping = useRef(false);
  const [videoReady, setVideoReady] = useState(player.playing);
  const { showHint, translateX, completeSwipe } =
    useMappingDiscovery(videoReady && !!onOpenMapping);

  // Keep the latest onError without re-subscribing the status listener.
  const onErrorRef = useRef(onError);
  useEffect(() => {
    onErrorRef.current = onError;
  }, [onError]);

  useEffect(() => {
    const playingSub = player.addListener("playingChange", ({ isPlaying }) => {
      setPlaying(isPlaying);
      if (isPlaying) setVideoReady(true);
    });
    const sub = player.addListener("statusChange", ({ status }) => {
      if (status === "error") onErrorRef.current?.();
    });
    if (player.status === "error") onErrorRef.current?.();
    return () => {
      sub.remove();
      playingSub.remove();
    };
  }, [player]);

  useFocusEffect(
    useCallback(() => {
      openingMapping.current = false;
      if (resumeOnFocus.current) player.play();
      return () => {
        try {
          if (!openingMapping.current) resumeOnFocus.current = player.playing;
          player.pause();
        } catch {
          // player already released on unmount
        }
      };
    }, [player]),
  );

  const openMapping = useCallback((fromSwipe = false) => {
    if (!onOpenMapping || openingMapping.current) return;
    openingMapping.current = true;
    resumeOnFocus.current = player.playing;
    player.pause();
    onOpenMapping();
    if (fromSwipe) completeSwipe();
  }, [onOpenMapping, player, completeSwipe]);

  const togglePlayback = useCallback(() => {
    if (openingMapping.current) return;
    if (player.playing) player.pause();
    else player.play();
  }, [player]);

  const gesture = useMemo(() => {
    const swipeLeft = Gesture.Pan()
      .enabled(!!onOpenMapping)
      .maxPointers(1)
      .minDistance(10)
      .failOffsetY([-60, 60])
      .runOnJS(true)
      // eslint-disable-next-line react-hooks/refs -- Gesture.onEnd registers a gesture callback, not invoked during render.
      .onEnd((e, success) => {
        const dx = -e.translationX; // distance leftward
        const farEnough = dx > 50 || (dx > 25 && -e.velocityX > 500);
        const horizontal = dx > Math.abs(e.translationY) * 1.5;
        if (success && farEnough && horizontal) openMapping(true);
      });

    const tap = Gesture.Tap()
      .maxDistance(10)
      .runOnJS(true)
      // eslint-disable-next-line react-hooks/refs -- Gesture.onEnd registers a gesture callback, not invoked during render.
      .onEnd((_, success) => {
        if (success) togglePlayback();
      });

    return Gesture.Exclusive(swipeLeft, tap);
  }, [onOpenMapping, openMapping, togglePlayback]);

  const cycleCaptionMode = useCallback(() => {
    setCaptionMode(
      (m) =>
        CAPTION_MODES[(CAPTION_MODES.indexOf(m) + 1) % CAPTION_MODES.length],
    );
  }, []);

  const captionBottom = controlsHeight + CAPTION_GAP;

  return (
    <View style={styles.container}>
      <VideoView
        pointerEvents="none"
        player={player}
        style={StyleSheet.absoluteFill}
        contentFit="cover"
        nativeControls={false}
        onFirstFrameRender={() => setVideoReady(true)}
      />

      {/* Native recognition gives the left swipe priority over play/pause. */}
      <GestureDetector gesture={gesture}>
        <View
          collapsable={false}
          style={StyleSheet.absoluteFill}
          accessible
          onAccessibilityTap={togglePlayback}
          accessibilityRole="button"
          accessibilityLabel={playing ? "Pause video" : "Play video"}
          accessibilityHint="Swipe left for word meanings"
          accessibilityActions={[
            { name: "mapping", label: "Open Language Mapping" },
          ]}
          onAccessibilityAction={({ nativeEvent }) => {
            if (nativeEvent.actionName === "mapping") openMapping();
          }}
        />
      </GestureDetector>

      {!playing && (
        <View style={styles.pausedIndicator} pointerEvents="none">
          <View style={styles.pausedIcon}>
            <Ionicons name="play" size={32} color={Colors.onPrimary} />
          </View>
        </View>
      )}

      {segments && segments.length > 0 && (
        <CaptionLayer
          player={player}
          segments={segments}
          mode={captionMode}
          bottom={captionBottom}
        />
      )}

      <View
        pointerEvents="box-none"
        style={[styles.topRow, { top: insets.top + Spacing.space12 }]}
      >
        {showHint && (
          <View pointerEvents="none" style={styles.mappingHint}>
            <Animated.View style={{ transform: [{ translateX }] }}>
              <Ionicons name="arrow-back" size={28} color={Colors.onPrimary} />
            </Animated.View>
            <Text style={styles.mappingHintText}>Swipe left for word meanings</Text>
          </View>
        )}
        {segments && segments.length > 0 && (
          <Pressable
            onPress={cycleCaptionMode}
            style={styles.toggle}
            accessibilityRole="button"
            accessibilityLabel={`Captions: ${captionMode}. Tap to change.`}
            hitSlop={Spacing.spaceSm}
          >
            <Text style={styles.toggleText}>{MODE_LABEL[captionMode]}</Text>
          </Pressable>
        )}
      </View>

      <View
        style={[
          styles.controls,
          { paddingBottom: Math.max(insets.bottom, Spacing.spaceSm) },
        ]}
        pointerEvents="box-none"
        onLayout={(e) => setControlsHeight(e.nativeEvent.layout.height)}
      >
        <ProgressBar player={player} />
      </View>
    </View>
  );
}

export default ReelPlayer;
