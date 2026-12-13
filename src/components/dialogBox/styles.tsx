import { BorderRadius, Colors, FontSize, Layout, Spacing } from "@/constants/theme";
import { StyleSheet } from "react-native";
export default StyleSheet.create({
  backdrop: { flex: 1, backgroundColor: Colors.backdrop, justifyContent: "center", alignItems: "center", padding: Spacing.spaceLg },
  card: { width: "100%", maxWidth: Layout.dialogMaxWidth, maxHeight: "100%", backgroundColor: Colors.surfaceContainerLowest, borderRadius: BorderRadius.card, overflow: "hidden" },
  content: { padding: Spacing.space20 },
  title: { ...FontSize.headlineSm, color: Colors.onSurface, marginBottom: Spacing.spaceSm },
  message: { ...FontSize.bodyMd, color: Colors.onSurfaceVariant, marginBottom: Spacing.space20 },
  actions: { flexDirection: "row", flexWrap: "wrap", justifyContent: "flex-end", gap: Spacing.space12 },
  actionsColumn: { flexDirection: "column", alignItems: "stretch" },
  button: { flexGrow: 1, flexShrink: 1 },
  buttonFull: { width: "100%" },
});
