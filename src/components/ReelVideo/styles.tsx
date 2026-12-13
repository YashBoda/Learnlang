import { BorderRadius, Colors, FontSize, Layout, Spacing } from "@/constants/theme";
import { StyleSheet } from "react-native";
export default StyleSheet.create({
  container: { flex: 1, width: "100%", backgroundColor: Colors.mainBlack },
  wrapper: { position: "absolute", left: 0, right: 0, alignItems: "center", paddingHorizontal: Spacing.spaceMd },
  box: { backgroundColor: Colors.mediaOverlay, borderRadius: BorderRadius.xl, paddingHorizontal: Spacing.spaceMd, paddingVertical: Spacing.spaceSm, maxWidth: "100%" },
  local: { ...FontSize.bodyLg, lineHeight: 22, fontWeight: "600", color: Colors.onPrimary, textAlign: "center" },
  englishSub: { ...FontSize.bodyMd, lineHeight: 20, color: Colors.mediaMuted, textAlign: "center", marginTop: Spacing.spaceXs },
  romanized: { ...FontSize.bodyMd, lineHeight: 20, color: Colors.mediaMuted, fontStyle: "italic", textAlign: "center", marginTop: Spacing.spaceXs },
  pausedIndicator: { ...StyleSheet.absoluteFill, alignItems: "center", justifyContent: "center" },
  pausedIcon: { width: 64, height: 64, borderRadius: BorderRadius.full, backgroundColor: Colors.mediaOverlay, alignItems: "center", justifyContent: "center" },
  topRow: {
    position: "absolute",
    left: Spacing.space12,
    right: Spacing.space12,
    flexDirection: "row",
    justifyContent: "flex-end",
    alignItems: "flex-start",
    gap: Spacing.spaceSm,
  },
  toggle: { minHeight: Layout.touchTarget, justifyContent: "center", backgroundColor: Colors.mediaOverlay, borderRadius: BorderRadius.full, paddingHorizontal: Spacing.spaceMd, paddingVertical: Spacing.spaceSm },
  toggleText: { ...FontSize.labelMd, color: Colors.onPrimary },
  mappingHint: {
    flexShrink: 1,
    alignItems: "center",
    paddingHorizontal: Spacing.spaceMd,
    paddingVertical: Spacing.spaceSm,
    borderRadius: BorderRadius.card,
    backgroundColor: Colors.mediaOverlay,
  },
  mappingHintText: { ...FontSize.labelLg, textAlign: "center", color: Colors.onPrimary },
  controls: { position: "absolute", left: 0, right: 0, bottom: 0, paddingTop: Spacing.spaceSm, backgroundColor: Colors.mediaOverlay },
});
