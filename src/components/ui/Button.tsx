import {
  BorderRadius,
  Colors,
  FontSize,
  Layout,
  Opacity,
  Spacing,
} from "@/constants/theme";
import { Ionicons } from "@expo/vector-icons";
import {
  ActivityIndicator,
  Pressable,
  StyleSheet,
  Text,
  type StyleProp,
  type ViewStyle,
} from "react-native";

export type ButtonVariant = "primary" | "secondary" | "destructive";
type Props = {
  label: string;
  onPress: () => void;
  variant?: ButtonVariant;
  icon?: keyof typeof Ionicons.glyphMap;
  loading?: boolean;
  disabled?: boolean;
  style?: StyleProp<ViewStyle>;
};

export function Button({
  label,
  onPress,
  variant = "primary",
  icon,
  loading = false,
  disabled = false,
  style,
}: Props) {
  const color =
    variant === "primary"
      ? Colors.onPrimary
      : variant === "destructive"
        ? Colors.error
        : Colors.primary;
  return (
    <Pressable
      onPress={onPress}
      disabled={disabled || loading}
      accessibilityRole="button"
      accessibilityLabel={label}
      accessibilityState={{ disabled: disabled || loading, busy: loading }}
      style={({ pressed }) => [
        styles.base,
        styles[variant],
        style,
        pressed && styles.pressed,
        (disabled || loading) && styles.disabled,
      ]}
    >
      {loading ? (
        <ActivityIndicator color={color} />
      ) : icon ? (
        <Ionicons
          name={icon}
          size={FontSize.headlineSm.fontSize}
          color={color}
        />
      ) : null}
      <Text style={[styles.label, { color }]}>{label}</Text>
    </Pressable>
  );
}

const styles = StyleSheet.create({
  base: {
    alignSelf: "stretch",
    minHeight: Layout.touchTarget,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: Spacing.spaceSm,
    paddingHorizontal: Spacing.spaceMd,
    paddingVertical: Spacing.space12,
    borderRadius: BorderRadius.xl,
    borderWidth: 1,
    borderColor: Colors.transparent,
  },
  primary: { backgroundColor: Colors.primary },
  secondary: { backgroundColor: Colors.primaryFixed },
  destructive: {
    backgroundColor: Colors.transparent,
    borderColor: Colors.error,
  },
  label: { ...FontSize.labelLg, flexShrink: 1, textAlign: "center" },
  pressed: { opacity: Opacity.pressed },
  disabled: { opacity: Opacity.disabled },
});
