import { BorderRadius, Colors, FontSize, Spacing } from "@/constants/theme";
import { StyleSheet } from "react-native";
import { sharedStyles } from "./shared";
export default StyleSheet.create({
  hero: { alignItems: "center", gap: Spacing.spaceSm },
  iconBox: sharedStyles.heroIcon,
  title: { ...sharedStyles.title, ...FontSize.headlineLg, textAlign: "center" },
  subtitle: { ...sharedStyles.subtitle, textAlign: "center", marginBottom: Spacing.spaceMd },
  supportRow: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: Spacing.spaceXs, marginTop: Spacing.spaceSm },
  supportText: { ...FontSize.bodySm, color: Colors.onSurfaceVariant, flexShrink: 1 },
  stepsCard: { ...sharedStyles.card, marginTop: Spacing.spaceXl, gap: Spacing.spaceMd },
  stepRow: { flexDirection: "row", alignItems: "center", gap: Spacing.space12 },
  stepBadge: { minWidth: Spacing.spaceXl, minHeight: Spacing.spaceXl, padding: Spacing.spaceXs, borderRadius: BorderRadius.full, backgroundColor: Colors.primaryFixed, alignItems: "center", justifyContent: "center" },
  stepBadgeText: { ...FontSize.labelMd, color: Colors.primary },
  stepText: { ...FontSize.bodyMd, color: Colors.onSurface, flex: 1 },
});
