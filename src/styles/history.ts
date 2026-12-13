import { StyleSheet } from "react-native";
import { BorderRadius, Colors, FontSize, Layout, Spacing } from "@/constants/theme";
import { sharedStyles } from "./shared";
export default StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: Colors.background,
  },
  listContent: sharedStyles.content,

  titleRow: {
    flexDirection: "row",
    alignItems: "baseline",
    flexWrap: "wrap",
    gap: Spacing.spaceSm,
    justifyContent: "space-between",
    paddingTop: Spacing.spaceSm,
    paddingBottom: Spacing.spaceMd,
  },
  title: {
    ...FontSize.headlineLg,
    color: Colors.onBackground,
  },
  count: {
    ...FontSize.labelMd,
    fontWeight: "600",
    color: Colors.secondary,
  },

  searchBox: {
    flexDirection: "row",
    alignItems: "center",
    gap: Spacing.space10,
    minHeight: Layout.touchTarget,
    paddingHorizontal: Spacing.spaceMd,
    borderRadius: BorderRadius.card,
    backgroundColor: Colors.surfaceContainerLow,
    borderWidth: 1,
    borderColor: Colors.outlineVariant,
  },
  searchInput: {
    flex: 1,
    minWidth: 0,
    ...FontSize.bodyMd,
    color: Colors.onSurface,
    paddingVertical: Spacing.none,
  },

  segment: {
    flexWrap: "wrap",
    gap: Spacing.spaceXs,
    marginBottom: Spacing.spaceMd,
    flexDirection: "row",
    marginTop: Spacing.space12,
    padding: Spacing.spaceXs,
    borderRadius: BorderRadius.card,
    backgroundColor: Colors.surfaceContainer,
  },
  segmentItem: {
    minHeight: Layout.touchTarget,
    minWidth: "28%",
    paddingHorizontal: Spacing.spaceXs,
    flex: 1,
    flexDirection: "row",
    alignItems: "center",
    justifyContent: "center",
    gap: Spacing.spaceHalf,
    paddingVertical: Spacing.spaceSm,
    borderRadius: BorderRadius.xl,
  },
  segmentItemActive: {
    backgroundColor: Colors.primary,
  },
  segmentText: {
    flexShrink: 1,
    textAlign: "center",
    ...FontSize.labelMd,
    fontWeight: "600",
    color: Colors.onSurfaceVariant,
  },
  segmentTextActive: {
    color: Colors.onPrimary,
  },

  chipRow: {
    gap: Spacing.spaceSm,
    paddingTop: Spacing.space12,
    paddingBottom: Spacing.spaceMd,
  },
  chip: {
    minHeight: Layout.touchTarget,
    justifyContent: "center",
    paddingHorizontal: Spacing.spaceMd,
    paddingVertical: Spacing.spaceSm,
    borderRadius: BorderRadius.full,
    backgroundColor: Colors.surfaceContainerLowest,
    borderWidth: 1,
    borderColor: Colors.outlineVariant,
  },
  chipActive: {
    backgroundColor: Colors.primaryFixed,
    borderColor: Colors.primary,
  },
  chipText: {
    ...FontSize.labelMd,
    fontWeight: "600",
    color: Colors.onSurfaceVariant,
  },
  chipTextActive: {
    color: Colors.onPrimaryFixedVariant,
  },

  /* Empty state */
  empty: {
    flex: 1,
    alignItems: "center",
    justifyContent: "center",
    paddingTop: Spacing.space3xl,
    paddingHorizontal: Spacing.spaceLg,
  },
  emptyIcon: {
    width: Layout.avatar,
    height: Layout.avatar,
    borderRadius: BorderRadius.full,
    alignItems: "center",
    justifyContent: "center",
    backgroundColor: Colors.primaryFixed,
    marginBottom: Spacing.spaceMd,
  },
  emptyTitle: {
    ...FontSize.headlineSm,
    fontWeight: "700",
    color: Colors.onSurface,
    textAlign: "center",
  },
  emptyText: {
    marginTop: Spacing.spaceHalf,
    ...FontSize.bodyMd,
    color: Colors.onSurfaceVariant,
    textAlign: "center",
  },
  clearBtn: {
    marginTop: Spacing.space20,
    paddingHorizontal: Spacing.space20,
    paddingVertical: Spacing.space10,
    borderRadius: BorderRadius.full,
    backgroundColor: Colors.primary,
  },
});
