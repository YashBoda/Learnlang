import { Colors, FontSize, Spacing } from "@/constants/theme";
import { StyleSheet } from "react-native";
export default StyleSheet.create({
  container: { flex: 1, backgroundColor: Colors.background },
  logo: { flexDirection: "row", alignItems: "center", justifyContent: "center", gap: Spacing.spaceSm, paddingHorizontal: Spacing.spaceMd, paddingVertical: Spacing.spaceSm },
  name: { ...FontSize.headlineSm, color: Colors.primary, flexShrink: 1 },
});
