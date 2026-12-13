import { Colors } from "@/constants/theme";
import { formatTime } from "@/utils/func";
import Slider from "@react-native-community/slider";
import { type VideoPlayer } from "expo-video";
import { memo, useEffect, useRef, useState } from "react";
import { Text, View } from "react-native";
import styles from "./styles";

const ProgressBar = ({ player }: { player: VideoPlayer }) => {
  const [position, setPosition] = useState(player.currentTime);
  const [duration, setDuration] = useState(Number.isFinite(player.duration) ? Math.max(0, player.duration) : 0);
  const seekingRef = useRef(false);
  const ignoreUntilRef = useRef(0);
  const playerRef = useRef<VideoPlayer | null>(null);

  useEffect(() => {
    // Store the current player so event handlers (which run after render)
    // can access it without mutating the `player` prop directly.
    playerRef.current = player;
    seekingRef.current = false;
    ignoreUntilRef.current = 0;

    const timeSub = player.addListener("timeUpdate", ({ currentTime }) => {
      if (seekingRef.current || Date.now() < ignoreUntilRef.current) return;
      setPosition(currentTime);
    });
    const loadSub = player.addListener("sourceLoad", ({ duration }) => {
      setDuration(Number.isFinite(duration) ? Math.max(0, duration) : 0);
    });

    return () => {
      playerRef.current = null;
      timeSub.remove();
      loadSub.remove();
    };
  }, [player]);

  const onSlidingComplete = (value: number) => {
    const target = playerRef.current;
    try {
      if (target && duration > 0 && Number.isFinite(value)) {
        const position = Math.max(0, Math.min(value, duration));
        target.currentTime = position;
        setPosition(position);
        ignoreUntilRef.current = Date.now() + 300;
      }
    } catch {
      // The native player can be released while a slider gesture completes.
    } finally {
      seekingRef.current = false;
    }
  };

  return (
    <>
      <View style={styles.timeRow} pointerEvents="none">
        <Text style={styles.time}>{formatTime(position)}</Text>
        <Text style={styles.time}>{formatTime(duration)}</Text>
      </View>

      <View style={styles.sliderRow}>
      <Slider
        accessibilityLabel="Video progress"
        disabled={duration <= 0}
        style={styles.slider}
        minimumValue={0}
        maximumValue={duration > 0 ? duration : 1}
        value={Math.min(position, duration || 1)}
        onSlidingStart={() => {
          seekingRef.current = true;
        }}
        onValueChange={(v) => {
          if (seekingRef.current) setPosition(v);
        }}
        onSlidingComplete={onSlidingComplete}
        minimumTrackTintColor={Colors.primaryFixedDim}
        maximumTrackTintColor={Colors.mediaTrack}
        thumbTintColor={Colors.primaryFixedDim}
      />
      </View>
    </>
  );
};

export default memo(ProgressBar);
