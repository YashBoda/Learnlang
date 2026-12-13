import { Colors, FontSize, Spacing } from "@/constants/theme";
import type { PropsWithChildren } from "react";
import { StyleSheet, Text, View } from "react-native";

type Props = PropsWithChildren<{ title: string }>;

/** Consistent section header and spacing for grouped screen content. */
export function SettingsSection({ title, children }: Props) {
  return (
    <View style={styles.section}>
      <Text accessibilityRole="header" style={styles.label}>
        {title}
      </Text>
      {children}
    </View>
  );
}

const styles = StyleSheet.create({
  section: {
    gap: Spacing.spaceSm,
  },
  label: {
    ...FontSize.labelMd,
    fontWeight: "600",
    letterSpacing: 0.6,
    textTransform: "uppercase",
    color: Colors.onSurfaceVariant,
    paddingHorizontal: Spacing.spaceXs,
  },
});
