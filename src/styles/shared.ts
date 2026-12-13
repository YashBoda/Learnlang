import { StyleSheet } from "react-native";
import { BorderRadius, Colors, FontSize, Layout, Spacing } from "@/constants/theme";

export const sharedStyles = StyleSheet.create({
  content: { flexGrow: 1, width: "100%", maxWidth: Layout.contentMaxWidth, alignSelf: "center", paddingHorizontal: Spacing.gutter, paddingTop: Spacing.spaceLg, paddingBottom: Spacing.spaceXl },
  card: { padding: Spacing.spaceMd, borderRadius: BorderRadius.card, backgroundColor: Colors.surfaceContainerLowest, borderWidth: 1, borderColor: Colors.outlineVariant },
  title: { ...FontSize.headlineMd, color: Colors.onSurface },
  subtitle: { ...FontSize.bodyMd, color: Colors.onSurfaceVariant },
  heroIcon: { width: Layout.heroIcon, height: Layout.heroIcon, borderRadius: BorderRadius.hero, backgroundColor: Colors.primaryFixed, alignItems: "center", justifyContent: "center", marginBottom: Spacing.spaceMd },
});
