import { Colors, FontSize, Layout, Spacing } from "@/constants/theme";
import { StyleSheet } from "react-native";
export default StyleSheet.create({
  timeRow: { flexDirection: "row", justifyContent: "space-between", paddingHorizontal: Spacing.spaceMd, marginBottom: Spacing.spaceXs },
  sliderRow: { paddingHorizontal: Spacing.spaceSm },
  slider: { width: "100%", height: Layout.touchTarget, transform: [{ scaleY: 1.2 }] },
  time: { ...FontSize.labelMd, color: Colors.onPrimary, fontVariant: ["tabular-nums"] },
});
