import { BorderRadius, Colors, FontSize, Layout, Spacing } from "@/constants/theme";
import { StyleSheet } from "react-native";
import { sharedStyles } from "./shared";

export default StyleSheet.create({
  header: {
    paddingTop: Spacing.spaceSm,
    gap: Spacing.spaceXs,
  },
  title: {
    ...FontSize.headlineLg,
    color: Colors.onBackground,
  },
  subtitle: sharedStyles.subtitle,
  sections: {
    marginTop: Spacing.spaceLg,
    gap: Spacing.spaceLg,
  },
  profileCard: {
    ...sharedStyles.card,
    flexDirection: "row",
    alignItems: "center",
    gap: Spacing.spaceMd,
  },
  avatar: {
    width: Layout.avatar,
    height: Layout.avatar,
    flexShrink: 0,
    borderRadius: BorderRadius.full,
    overflow: "hidden",
    backgroundColor: Colors.primaryFixed,
    alignItems: "center",
    justifyContent: "center",
  },
  avatarImage: {
    width: "100%",
    height: "100%",
  },
  profileDetails: {
    flex: 1,
    minWidth: 0,
    gap: Spacing.spaceXs,
  },
  profileName: {
    ...FontSize.headlineSm,
    color: Colors.onSurface,
  },
  profileEmail: {
    ...FontSize.bodyMd,
    color: Colors.onSurfaceVariant,
  },
  emptyCard: {
    ...sharedStyles.card,
    alignItems: "center",
    padding: Spacing.spaceLg,
    gap: Spacing.spaceSm,
  },
  emptyTitle: {
    ...FontSize.headlineSm,
    color: Colors.onSurface,
  },
  emptySubtitle: {
    ...sharedStyles.subtitle,
    textAlign: "center",
    marginBottom: Spacing.spaceXs,
  },
});
