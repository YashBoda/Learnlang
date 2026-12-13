import ReelVideo from "@/components/ReelVideo";
import ReelFeedbackMenu from "@/components/ReelVideo/FeedbackMenu";
import { appString } from "@/constants/appString";
import { ERROR_COPY, ErrorKind } from "@/constants/constant";
import { Colors } from "@/constants/theme";
import { usePlaybackToken } from "@/hooks/usePlaybackToken";
import { useReelLlmOutput } from "@/hooks/useReelLlmOutput";
import { useProcessedReel } from "@/hooks/useReels";
import { ApiError } from "@/lib/api";
import { getReelVideoSource } from "@/services/reels";
import styles from "@/styles/reel-player";
import { validShortcode } from "@/utils/reelValidation";
import { useAuth } from "@clerk/expo";
import { useLocalSearchParams, useRouter } from "expo-router";
import { useEffect, useRef, useState } from "react";
import { ActivityIndicator, Alert } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

export default function ReelPlayerScreen() {
  const { sessionId } = useAuth();
  const params = useLocalSearchParams<{
    shortcode?: string | string[];
    source?: string | string[];
  }>();
  const shortcode = Array.isArray(params.shortcode)
    ? (params.shortcode[0] ?? "")
    : (params.shortcode ?? "");
  const reelId = validShortcode(shortcode) ? shortcode : "";
  const source = Array.isArray(params.source)
    ? params.source[0]
    : params.source;
  const mode = source === "history" || source === "pending" ? source : "processed";
  return (
    <ReelPlayerContent
      key={JSON.stringify([sessionId, reelId, mode])}
      reelId={reelId}
      mode={mode}
    />
  );
}

function ReelPlayerContent({
  reelId,
  mode,
}: {
  reelId: string;
  mode: "history" | "pending" | "processed";
}) {
  const router = useRouter();
  const { getToken } = useAuth();
  const fromHistory = mode === "history";
  // Each playback retry obtains credentials before mounting a new player.
  const [retryCount, setRetryCount] = useState(0);
  const [playbackFailed, setPlaybackFailed] = useState(false);
  const processedReel = useProcessedReel(reelId, mode, !fromHistory);
  const historyReel = useReelLlmOutput(reelId, fromHistory);
  const {
    isSuccess,
    isError,
    isFetching,
    error,
    refetch,
    data: captionObj,
  } = fromHistory ? historyReel : processedReel;

  const { token: authToken, failed: tokenFailed } = usePlaybackToken(
    isSuccess,
    reelId,
    retryCount,
    getToken,
  );

  const videoSource = getReelVideoSource(isSuccess, reelId, authToken);

  const errorKind: ErrorKind | null = !reelId
    ? appString.reelPlayer.erroKind.invalid
    : isError && !isFetching
      ? appString.reelPlayer.erroKind.processFailed
      : playbackFailed || tokenFailed
        ? appString.reelPlayer.erroKind.fetchFailed
        : null;

  const showLoader = !errorKind && !videoSource;

  const handleRetry = () => {
    if (errorKind === appString.reelPlayer.erroKind.fetchFailed) {
      setPlaybackFailed(false);
      setRetryCount((c) => c + 1);
    } else {
      refetch();
    }
  };

  const handleClose = () => {
    if (router.canGoBack()) router.back();
    else router.replace("/(tabs)");
  };

  const actionsRef = useRef({ handleClose, handleRetry });
  useEffect(() => {
    actionsRef.current = { handleClose, handleRetry };
  });

  useEffect(() => {
    if (!errorKind) return;

    const responseData = error instanceof ApiError
      ? error.responseData as { detail?: { message?: unknown } | null } | undefined
      : undefined;
    const dynamicMessage =
      errorKind === appString.reelPlayer.erroKind.processFailed &&
      typeof responseData?.detail?.message === "string"
        ? responseData.detail.message
        : undefined;
    const alertMessage =
      dynamicMessage?.trim() || ERROR_COPY[errorKind].message;
    const retryable = errorKind !== appString.reelPlayer.erroKind.invalid;
    Alert.alert(
      ERROR_COPY[errorKind].title,
      alertMessage,
      [
        {
          text: retryable
            ? appString.reelPlayer.cancel
            : appString.reelPlayer.goBack,
          style: "cancel",
          onPress: () => actionsRef.current.handleClose(),
        },
        ...(retryable
          ? [
              {
                text: appString.reelPlayer.retry,
                style: "default" as const,
                onPress: () => actionsRef.current.handleRetry(),
              },
            ]
          : []),
      ],
      { cancelable: true, onDismiss: () => actionsRef.current.handleClose() },
    );
  }, [errorKind, error]);

  return (
    <SafeAreaView style={styles.container} edges={["left", "right"]}>
      {showLoader && (
        <ActivityIndicator size="large" color={Colors.onPrimaryFixedVariant} />
      )}

      {!errorKind && videoSource && captionObj && (
        <ReelVideo
          key={retryCount}
          reel_uri={videoSource}
          captionObj={captionObj}
          onError={() => setPlaybackFailed(true)}
          onOpenMapping={() => {
            console.log("LANGUAGE MAP");
            router.push({
              pathname: "/language-mapping",
              params: {
                shortcode: reelId,
                source: mode,
              },
            });
          }}
        />
      )}

      {!errorKind && <ReelFeedbackMenu shortcode={reelId} />}
    </SafeAreaView>
  );
}
