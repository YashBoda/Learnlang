import { BorderRadius, Colors, FontSize, Layout, Spacing } from "@/constants/theme";
import { StyleSheet } from "react-native";

const THUMB_W = Layout.thumbnailWidth;
const THUMB_H = Layout.thumbnailHeight;

const styles = StyleSheet.create({
  card: {
    flexDirection: "row",
    gap: Spacing.spaceMd,
    padding: Spacing.space10,
    borderRadius: BorderRadius.card,
    backgroundColor: Colors.surfaceContainerLowest,
    borderWidth: 1,
    borderColor: Colors.outlineVariant,
  },
  pendingCard: { backgroundColor: "#eeeeee" },
  dimmed: { opacity: 0.6 },
  pendingBadge: { backgroundColor: Colors.tertiaryFixed },
  pendingText: { color: Colors.tertiary },
  cardPressed: {
    backgroundColor: Colors.surfaceContainerLow,
  },
  thumbWrap: {
    flexShrink: 0,
    width: THUMB_W,
    height: THUMB_H,
    borderRadius: BorderRadius.xl,
    overflow: "hidden",
    backgroundColor: Colors.surfaceContainer,
  },
  thumb: {
    width: THUMB_W,
    height: THUMB_H,
  },
  thumbFallback: {
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: Colors.surfaceContainerHigh,
  },
  durationPill: {
    position: "absolute",
    left: Spacing.spaceHalf,
    bottom: Spacing.spaceHalf,
    paddingHorizontal: Spacing.spaceSm,
    paddingVertical: Spacing.spaceXs,
    borderRadius: BorderRadius.full,
    backgroundColor: Colors.backdrop,
    ...FontSize.labelSm,
    fontWeight: "700",
    color: Colors.onPrimary,
  },
  cardBody: {
    minWidth: 0,
    flex: 1,
    justifyContent: "space-between",
    paddingVertical: Spacing.space2xs,
    paddingRight: Spacing.spaceXs,
  },
  channelRow: {
    flexDirection: "row",
    alignItems: "center",
    gap: Spacing.spaceHalf,
  },
  channel: {
    flexShrink: 1,
    ...FontSize.bodyMd,
    fontWeight: "700",
    color: Colors.onSurface,
  },
  description: {
    marginTop: Spacing.spaceHalf,
    ...FontSize.labelMd,
    color: Colors.onSurfaceVariant,
  },
  descriptionEmpty: {
    fontStyle: "italic",
    color: Colors.outline,
  },
  metaRow: {
    flexWrap: "wrap",
    gap: Spacing.spaceSm,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "space-between",
    marginTop: Spacing.spaceSm,
  },
  langBadge: {
    maxWidth: "100%",
    flexDirection: "row",
    alignItems: "center",
    gap: Spacing.spaceXs,
    paddingHorizontal: Spacing.spaceSm,
    paddingVertical: Spacing.spaceXs,
    borderRadius: BorderRadius.lg,
    backgroundColor: Colors.secondaryContainer,
  },
  langText: {
    flexShrink: 1,
    ...FontSize.labelSm,
    fontWeight: "600",
    color: Colors.onSecondaryContainer,
  },
  likes: {
    ...FontSize.labelMd,
    color: Colors.outline,
  },
});

export default styles;
