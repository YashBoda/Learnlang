import { BorderRadius, Colors, Layout, Spacing } from "@/constants/theme";
import { StyleSheet } from "react-native";

export default StyleSheet.create({
  screen: { flex: 1, backgroundColor: Colors.mainBlack },
  content: {
    flex: 1,
    width: "100%",
    maxWidth: Layout.contentMaxWidth,
    alignSelf: "center",
    paddingHorizontal: Spacing.gutter,
  },
  toolbar: { flexDirection: "row", alignItems: "center", paddingVertical: Spacing.space12 },
  back: { width: Layout.touchTarget, height: Layout.touchTarget, justifyContent: "center" },
  title: { flex: 1, color: Colors.onPrimary, fontSize: 20, fontWeight: "600" },
  searchButton: {
    width: Layout.touchTarget,
    height: Layout.touchTarget,
    alignItems: "center",
    justifyContent: "center",
  },
  searchBar: {
    flexDirection: "row",
    alignItems: "center",
    backgroundColor: Colors.darkCharcoal,
    borderRadius: BorderRadius.xl,
    paddingLeft: Spacing.space12,
  },
  searchInput: { flex: 1, minHeight: Layout.touchTarget, color: Colors.onPrimary, fontSize: 16 },
  matchedRow: { backgroundColor: "#21172e" },
  match: { backgroundColor: "#d9baff", color: Colors.mainBlack },
  header: { flexDirection: "row", borderBottomWidth: 1, borderBottomColor: "#b98af4" },
  heading: { color: "#b98af4", fontSize: 14, fontWeight: "600" },
  row: { flexDirection: "row", borderBottomWidth: StyleSheet.hairlineWidth, borderBottomColor: Colors.mediaTrack },
  cell: { flex: 1, color: Colors.onPrimary, fontSize: 16, paddingHorizontal: Spacing.spaceSm, paddingVertical: Spacing.spaceLg, textAlign: "center" },
  divider: { borderLeftWidth: StyleSheet.hairlineWidth, borderLeftColor: Colors.mediaTrack },
  empty: { color: Colors.mediaMuted, textAlign: "center", paddingVertical: Spacing.spaceXl },
  list: { paddingBottom: Spacing.spaceLg },
});
