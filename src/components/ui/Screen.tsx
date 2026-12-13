import type { PropsWithChildren } from "react";
import { ScrollView, StyleSheet } from "react-native";
import { SafeAreaView, type Edge } from "react-native-safe-area-context";
import { Colors } from "@/constants/theme";
import { sharedStyles } from "@/styles/shared";

type Props = PropsWithChildren<{ edges?: Edge[] }>;

/** Tab screens omit bottom insets because the tab navigator owns them. */
export function Screen({ children, edges = ["top", "left", "right"] }: Props) {
  return (
    <SafeAreaView style={screenStyles.container} edges={edges}>
      <ScrollView contentContainerStyle={screenStyles.content} keyboardShouldPersistTaps="handled">
        {children}
      </ScrollView>
    </SafeAreaView>
  );
}

export const screenStyles = StyleSheet.create({
  container: { flex: 1, backgroundColor: Colors.background },
  content: sharedStyles.content,
});
