import { Colors } from "@/constants/theme";
import { useThumbnailSource } from "@/hooks/useThumbnailSource";
import type { ProcessedReel as Reel } from "@/services/reels";
import { formatTime } from "@/utils/func";
import { Ionicons } from "@expo/vector-icons";
import { Image, type ImageSource } from "expo-image";
import { useState } from "react";
import { Pressable, Text, View } from "react-native";
import styles from "./styles";

export type { Reel };

const LANGUAGE_NAMES: Record<string, string> = {
  en: "English",
  hi: "Hindi",
  gu: "Gujarati",
  es: "Spanish",
  fr: "French",
  de: "German",
  pt: "Portuguese",
  ar: "Arabic",
  ja: "Japanese",
  ko: "Korean",
  ru: "Russian",
  id: "Indonesian",
  tr: "Turkish",
};

export const languageLabel = (code: string) =>
  LANGUAGE_NAMES[code.toLowerCase()] ?? code.toUpperCase();

export function HistoryReelCard({
  reel,
  onPress,
}: {
  reel: Reel;
  onPress?: (reel: Reel) => void;
}) {
  return <ReelCard reel={reel} onPress={onPress} />;
}

export function ReelCard({
  reel,
  onPress,
}: {
  reel: Reel;
  onPress?: (r: Reel) => void;
}) {
  const thumbnailSource = useThumbnailSource(reel.thumbnail_url);
  const [failedImage, setFailedImage] = useState<ImageSource | null>(null);
  const pending = reel.is_processed === false;
  const showThumb = thumbnailSource && failedImage !== thumbnailSource;
  const duration = reel.duration != null && Number.isFinite(reel.duration) && reel.duration >= 0
    ? formatTime(reel.duration)
    : null;

  return (
    <Pressable
      accessibilityRole={onPress ? "button" : undefined}
      accessibilityLabel={`${pending ? "Processing pending for" : "Open"} reel from ${reel.channel ?? "unknown channel"}${duration ? `, duration ${duration}` : ""}`}
      onPress={onPress ? () => onPress(reel) : undefined}
      android_ripple={{ color: Colors.surfaceContainer }}
      style={({ pressed }) => [styles.card, pending && styles.pendingCard, pressed && styles.cardPressed]}
    >
      <View style={[styles.thumbWrap, pending && styles.dimmed]}>
        {showThumb ? (
          <Image
            key={thumbnailSource.cacheKey}
            source={thumbnailSource}
            style={styles.thumb}
            contentFit="cover"
            onError={() => setFailedImage(thumbnailSource)}
          />
        ) : (
          <View style={[styles.thumb, styles.thumbFallback]}>
            <Ionicons name="film-outline" size={28} color={Colors.outline} />
          </View>
        )}

        {duration && <Text style={styles.durationPill}>{duration}</Text>}
      </View>

      <View style={styles.cardBody}>
        <View style={[styles.channelRow, pending && styles.dimmed]}>
          <Ionicons
            name="person-circle-outline"
            size={16}
            color={Colors.secondary}
          />
          <Text style={styles.channel} numberOfLines={1}>
            {reel.channel ?? "Unknown channel"}
          </Text>
        </View>

        <Text
          style={[
            styles.description,
            pending && styles.dimmed,
            !reel.description && styles.descriptionEmpty,
          ]}
          numberOfLines={3}
        >
          {reel.description?.trim() || "No description available"}
        </Text>

        <View style={styles.metaRow}>
          <View style={[styles.langBadge, pending && styles.pendingBadge]}>
            <Ionicons
              name={pending ? "time-outline" : "language-outline"}
              size={12}
              color={pending ? Colors.tertiary : Colors.onSecondaryContainer}
            />
            <Text style={[styles.langText, pending && styles.pendingText]}>
              {pending ? "Processing pending" : languageLabel(reel.language)}
            </Text>
          </View>
          {reel.like_count != null && (
            <Text style={styles.likes}>
              {reel.like_count.toLocaleString()}{" "}
              {reel.like_count === 1 ? "like" : "likes"}
            </Text>
          )}
        </View>
      </View>
    </Pressable>
  );
}
