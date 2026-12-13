import { ReelSegment } from "@/services/reels";
import type { VideoPlayer } from "expo-video";
import { memo, useEffect, useState } from "react";
import { Text, View } from "react-native";
import styles from "../ReelVideo/styles";
import type { CaptionMode } from "../ReelVideo";

/** Renders the caption text for the active segment according to the mode. */
const CaptionOverlay = ({
  segment,
  mode,
  bottom,
}: {
  segment: ReelSegment | null;
  mode: CaptionMode;
  bottom: number;
}) => {
  if (!segment) return null;

  const showLocal = mode === "all" || mode === "local";
  const showRomanized = mode === "all" || mode === "romanized";
  const showEnglish = mode === "all" || mode === "english";

  return (
    <View style={[styles.wrapper, { bottom }]} pointerEvents="none">
      <View style={styles.box}>
        {showLocal && <Text style={styles.local}>{segment.local.script}</Text>}
        {showRomanized && (
          <Text style={styles.romanized}>{segment.local.romanized}</Text>
        )}
        {showEnglish && <Text style={styles.englishSub}>{segment.english}</Text>}
      </View>
    </View>
  );
};

const CaptionLayer = ({
  player,
  segments,
  mode,
  bottom,
}: {
  player: VideoPlayer;
  segments: ReelSegment[];
  mode: CaptionMode;
  bottom: number;
}) => {
  const [active, setActive] = useState<{ segments: ReelSegment[]; index: number } | null>(null);

  useEffect(() => {
    if (mode === "off") return;

    const update = (currentTime: number) => {
      const next = segments.findIndex(
        (s) => currentTime >= s.start && currentTime < s.end,
      );
      // Only re-render when the active segment actually changes.
      setActive((prev) => (prev?.segments === segments && prev.index === next ? prev : { segments, index: next }));
    };
    // Synchronize immediately, including when captions are enabled while paused.
    update(player.currentTime);
    const sub = player.addListener("timeUpdate", ({ currentTime }) => update(currentTime));

    return () => sub.remove();
  }, [player, segments, mode]);

  return (
    <CaptionOverlay
      segment={mode !== "off" && active?.segments === segments ? segments[active.index] ?? null : null}
      mode={mode}
      bottom={bottom}
    />
  );
};

export default memo(CaptionLayer);
