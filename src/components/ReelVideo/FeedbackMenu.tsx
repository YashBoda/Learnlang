import dialogStyles from "@/components/dialogBox/styles";
import { Button } from "@/components/ui/Button";
import {
  BorderRadius,
  Colors,
  FontSize,
  Layout,
  Opacity,
  Spacing,
} from "@/constants/theme";
import { submitReelFeedback } from "@/services/reels";
import { Ionicons } from "@expo/vector-icons";
import { useRef, useState } from "react";
import {
  ActivityIndicator,
  KeyboardAvoidingView,
  Modal,
  Platform,
  Pressable,
  ScrollView,
  StyleSheet,
  Text,
  TextInput,
  View,
} from "react-native";
import {
  SafeAreaView,
  useSafeAreaInsets,
} from "react-native-safe-area-context";

export default function ReelFeedbackMenu({ shortcode }: { shortcode: string }) {
  const insets = useSafeAreaInsets();
  const [step, setStep] = useState<"options" | "feedback" | null>(null);
  const [feedback, setFeedback] = useState("");
  const [message, setMessage] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const inFlight = useRef(false);
  const canSubmit = feedback.trim().length > 0 && !submitting;
  const close = () => {
    if (inFlight.current) return;
    setStep(null);
    setMessage("");
  };
  const submit = async () => {
    if (!canSubmit || inFlight.current) return;
    inFlight.current = true;
    setSubmitting(true);
    setMessage("");
    try {
      await submitReelFeedback(shortcode, feedback);
      setFeedback("");
      setMessage("Thanks! Your feedback has been sent.");
    } catch {
      setMessage("Could not send feedback. Please try again.");
    } finally {
      inFlight.current = false;
      setSubmitting(false);
    }
  };

  return (
    <>
      <Pressable
        accessibilityRole="button"
        accessibilityLabel="More reel options"
        onPress={() => setStep("options")}
        style={({ pressed }) => [
          styles.more,
          {
            top: insets.top + Layout.touchTarget + Spacing.spaceLg,
            right: insets.right + Spacing.space12,
          },
          pressed && styles.pressed,
        ]}
      >
        <Ionicons
          name="ellipsis-vertical"
          size={FontSize.headlineMd.fontSize}
          color={Colors.onPrimary}
        />
      </Pressable>
      <Modal
        visible={step !== null}
        transparent
        animationType="fade"
        onRequestClose={close}
        statusBarTranslucent
      >
        <KeyboardAvoidingView
          style={styles.modal}
          behavior={Platform.OS === "ios" ? "padding" : "height"}
        >
          <SafeAreaView style={dialogStyles.backdrop}>
            <Pressable
              style={StyleSheet.absoluteFill}
              onPress={close}
              accessible={false}
            />
            <View style={dialogStyles.card} accessibilityViewIsModal>
              <ScrollView
                bounces={false}
                keyboardShouldPersistTaps="handled"
                contentContainerStyle={dialogStyles.content}
              >
                <View style={styles.header}>
                  <Text style={[dialogStyles.title, styles.title]}>
                    {step === "feedback" ? "Feedback" : "Reel options"}
                  </Text>
                  <Pressable
                    accessibilityRole="button"
                    accessibilityLabel="Close feedback menu"
                    disabled={submitting}
                    accessibilityState={{ disabled: submitting }}
                    onPress={close}
                    style={styles.close}
                  >
                    <Ionicons
                      name="close"
                      size={FontSize.headlineMd.fontSize}
                      color={Colors.onSurfaceVariant}
                    />
                  </Pressable>
                </View>
                {step === "options" ? (
                  <Button
                    label="Feedback"
                    icon="chatbubble-outline"
                    variant="secondary"
                    onPress={() => setStep("feedback")}
                  />
                ) : (
                  <>
                    <Text style={dialogStyles.message}>
                      Tell us what could be better about this reel.
                    </Text>
                    <View style={styles.inputRow}>
                      <TextInput
                        autoFocus
                        multiline
                        accessibilityLabel="Reel feedback"
                        placeholder="Write your feedback…"
                        placeholderTextColor={Colors.outline}
                        editable={!submitting}
                        value={feedback}
                        onChangeText={(value) => {
                          setFeedback(value);
                          setMessage("");
                        }}
                        maxLength={2000}
                        textAlignVertical="top"
                        style={styles.input}
                      />
                      <Pressable
                        accessibilityRole="button"
                        accessibilityLabel="Submit feedback"
                        accessibilityState={{
                          disabled: !canSubmit,
                          busy: submitting,
                        }}
                        disabled={!canSubmit}
                        onPress={submit}
                        style={({ pressed }) => [
                          styles.submit,
                          !canSubmit && styles.disabled,
                          pressed && styles.pressed,
                        ]}
                      >
                        {submitting ? (
                          <ActivityIndicator
                            size="small"
                            color={Colors.onPrimary}
                          />
                        ) : (
                          <Ionicons
                            name="arrow-up"
                            size={FontSize.headlineMd.fontSize}
                            color={Colors.onPrimary}
                          />
                        )}
                      </Pressable>
                    </View>
                    {!!message && (
                      <Text
                        accessibilityLiveRegion="polite"
                        style={styles.message}
                      >
                        {message}
                      </Text>
                    )}
                  </>
                )}
              </ScrollView>
            </View>
          </SafeAreaView>
        </KeyboardAvoidingView>
      </Modal>
    </>
  );
}

const styles = StyleSheet.create({
  modal: { flex: 1 },
  more: {
    position: "absolute",
    width: Layout.touchTarget,
    height: Layout.touchTarget,
    borderRadius: BorderRadius.full,
    backgroundColor: Colors.mediaOverlay,
    alignItems: "center",
    justifyContent: "center",
  },
  header: {
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    marginBottom: Spacing.spaceSm,
  },
  title: { flex: 1, marginBottom: 0 },
  close: {
    minWidth: Layout.touchTarget,
    minHeight: Layout.touchTarget,
    alignItems: "center",
    justifyContent: "center",
  },
  inputRow: {
    flexDirection: "row",
    alignItems: "flex-end",
    gap: Spacing.spaceSm,
  },
  input: {
    flex: 1,
    minHeight: Layout.touchTarget * 2,
    maxHeight: Layout.touchTarget * 4,
    borderWidth: 1,
    borderColor: Colors.outlineVariant,
    borderRadius: BorderRadius.xl,
    backgroundColor: Colors.surfaceContainerLow,
    padding: Spacing.space12,
    color: Colors.onSurface,
    ...FontSize.bodyLg,
  },
  submit: {
    width: Layout.touchTarget,
    height: Layout.touchTarget,
    borderRadius: BorderRadius.full,
    backgroundColor: Colors.primary,
    alignItems: "center",
    justifyContent: "center",
  },
  message: {
    ...FontSize.bodyMd,
    color: Colors.onSurfaceVariant,
    marginTop: Spacing.space12,
  },
  pressed: { opacity: Opacity.pressed },
  disabled: { opacity: Opacity.disabled },
});
