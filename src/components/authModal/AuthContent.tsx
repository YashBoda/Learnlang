import { AuthView, type AuthViewProps } from "@clerk/expo-native-components";
import { Ionicons } from "@expo/vector-icons";
import { Text, View } from "react-native";
import { Colors, FontSize, Layout } from "@/constants/theme";
import styles from "@/styles/auth";

/** Clerk owns the native form and its keyboard handling. Keep it full-height. */
export function AuthContent(props: Pick<AuthViewProps, "isDismissible" | "onDismiss">) {
  return (
    <View style={styles.container}>
      <AuthView {...props} mode="signInOrUp" logoMaxHeight={Layout.heroIcon} logo={
        <View style={styles.logo} accessible accessibilityLabel="LearnLang">
          <Ionicons name="language" size={FontSize.headlineLg.fontSize} color={Colors.primary} />
          <Text style={styles.name}>LearnLang</Text>
        </View>
      } />
    </View>
  );
}
