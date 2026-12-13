import { BorderRadius, Colors, FontSize, Layout, Opacity, Spacing } from "@/constants/theme";
import { submitAppFeedback } from "@/services/feedback";
import { Ionicons } from "@expo/vector-icons";
import { useRef, useState } from "react";
import { ActivityIndicator, Pressable, StyleSheet, Text, TextInput, View } from "react-native";
import Animated, { FadeIn, FadeOut, LinearTransition, ReduceMotion } from "react-native-reanimated";

const transition = LinearTransition.duration(220).reduceMotion(ReduceMotion.System);
const enter = FadeIn.duration(180).reduceMotion(ReduceMotion.System);
const exit = FadeOut.duration(120).reduceMotion(ReduceMotion.System);

export function AppFeedback() {
  const [expanded, setExpanded] = useState(false);
  const [comment, setComment] = useState("");
  const [focused, setFocused] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [status, setStatus] = useState<"success" | "error" | null>(null);
  const inFlight = useRef(false);
  const inputRef = useRef<TextInput>(null);
  const canSubmit = comment.trim().length > 0 && !submitting;

  const toggle = () => {
    if (expanded) inputRef.current?.blur();
    setExpanded((value) => !value);
  };

  const submit = async () => {
    if (!canSubmit || inFlight.current) return;
    inFlight.current = true;
    setSubmitting(true);
    setStatus(null);
    inputRef.current?.blur();
    try {
      await submitAppFeedback(comment);
      setComment("");
      setStatus("success");
    } catch {
      // Preserve the draft so a failed request can be retried.
      setStatus("error");
    } finally {
      inFlight.current = false;
      setSubmitting(false);
    }
  };

  return (
    <Animated.View layout={transition} style={styles.card}>
      <Pressable
        onPress={toggle}
        accessibilityRole="button"
        accessibilityLabel="Feedback?"
        accessibilityState={{ expanded }}
        style={({ pressed }) => [styles.row, pressed && styles.pressed]}
      >
        <Text style={styles.title}>Feedback?</Text>
        <Ionicons name={expanded ? "chevron-up" : "chevron-down"} size={18} color={Colors.outline} />
      </Pressable>

      {expanded && (
        <Animated.View entering={enter} exiting={exit} style={styles.content}>
          <Text style={styles.prompt}>Tell us how we can improve</Text>
          <TextInput
            ref={inputRef}
            accessibilityLabel="App feedback"
            value={comment}
            onChangeText={(value) => { setComment(value); setStatus(null); }}
            editable={!submitting}
            multiline
            textAlignVertical="top"
            placeholder="Share your thoughts…"
            placeholderTextColor={Colors.outline}
            underlineColorAndroid={Colors.transparent}
            selectionColor={Colors.primary}
            onFocus={() => setFocused(true)}
            onBlur={() => setFocused(false)}
            style={[styles.input, focused && styles.inputFocused]}
          />
          <View style={styles.footer}>
            <Text
              accessibilityLiveRegion="polite"
              style={[styles.message, status === "error" && styles.error]}
            >
              {status === "success"
                ? "Thanks! Your feedback has been sent."
                : status === "error"
                  ? "Could not send feedback. Please try again."
                  : ""}
            </Text>
            <Pressable
              onPress={submit}
              disabled={!canSubmit}
              accessibilityRole="button"
              accessibilityLabel={submitting ? "Sending feedback" : "Submit feedback"}
              accessibilityState={{ disabled: !canSubmit, busy: submitting }}
              style={({ pressed }) => [
                styles.submit,
                !canSubmit && styles.disabled,
                pressed && styles.pressed,
              ]}
            >
              {submitting
                ? <ActivityIndicator size="small" color={Colors.onPrimary} />
                : <Ionicons name="arrow-up" size={20} color={Colors.onPrimary} />}
            </Pressable>
          </View>
        </Animated.View>
      )}
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  card: {
    backgroundColor: Colors.surfaceContainerLowest,
    borderWidth: 1,
    borderColor: Colors.outlineVariant,
    borderRadius: BorderRadius.card,
    overflow: "hidden",
  },
  row: {
    minHeight: Layout.touchTarget,
    padding: Spacing.spaceMd,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    gap: Spacing.spaceSm,
  },
  title: { ...FontSize.labelLg, color: Colors.onSurface },
  content: { paddingHorizontal: Spacing.spaceMd, paddingBottom: Spacing.spaceMd, gap: Spacing.space12 },
  prompt: { ...FontSize.bodyMd, color: Colors.onSurfaceVariant },
  input: {
    ...FontSize.bodyMd,
    color: Colors.onSurface,
    minHeight: 112,
    maxHeight: 200,
    padding: Spacing.space12,
    borderWidth: 1,
    borderColor: Colors.outlineVariant,
    borderRadius: BorderRadius.xl,
    backgroundColor: Colors.surface,
  },
  inputFocused: { borderColor: Colors.primary, backgroundColor: Colors.surfaceContainerLowest },
  footer: { flexDirection: "row", alignItems: "center", gap: Spacing.space12 },
  message: { ...FontSize.bodySm, flex: 1, color: Colors.onSurfaceVariant },
  error: { color: Colors.error },
  submit: {
    width: Layout.touchTarget,
    height: Layout.touchTarget,
    borderRadius: BorderRadius.xl,
    backgroundColor: Colors.primary,
    alignItems: "center",
    justifyContent: "center",
  },
  disabled: { opacity: Opacity.disabled },
  pressed: { opacity: Opacity.pressed },
});
