import { BorderRadius, Colors, FontSize, Layout, Spacing } from "@/constants/theme";
import { Ionicons } from "@expo/vector-icons";
import { router, Tabs } from "expo-router";
import { Pressable, StyleSheet, Text, View } from "react-native";

function HeaderTitle() {
  return (
    <View style={styles.titleRow}>
      <View style={styles.logoBox}>
        <Ionicons name="language" size={16} color={Colors.primary} />
      </View>
      <Text style={styles.titleText}>LearnLang</Text>
    </View>
  );
}

function HeaderMenu() {
  return (
    <Pressable
      hitSlop={Spacing.space12}
      onPress={() => router.navigate("/(tabs)/settings")}
      accessibilityRole="button"
      style={styles.menu}
      accessibilityLabel="Open settings"
    >
      <Ionicons name="settings-outline" size={20} color={Colors.onSurface} />
    </Pressable>
  );
}

export default function TabsLayout() {
  return (
    <Tabs
      screenOptions={{
        headerShown: false,
        tabBarActiveTintColor: Colors.primary,
        tabBarInactiveTintColor: Colors.outline,
        tabBarStyle: {
          backgroundColor: Colors.surfaceContainerLowest,
          borderTopColor: Colors.outlineVariant,
        },
      }}
    >
      <Tabs.Screen
        name="index"
        options={{
          title: "Home",
          // Native header only on Home. Tabs has no back button by default.
          headerShown: true,
          headerTitle: () => <HeaderTitle />,
          headerTitleAlign: "left",
          headerRight: () => <HeaderMenu />,
          headerStyle: { backgroundColor: Colors.surfaceContainerLowest },
          headerShadowVisible: true,
          tabBarIcon: ({ color, size }) => (
            <Ionicons name="home" size={size} color={color} />
          ),
        }}
      />
      <Tabs.Screen
        name="history"
        options={{
          title: "History",
          tabBarIcon: ({ color, size }) => (
            <Ionicons name="time" size={size} color={color} />
          ),
        }}
      />
      <Tabs.Screen
        name="settings"
        options={{
          title: "Settings",
          tabBarIcon: ({ color, size }) => (
            <Ionicons name="settings" size={size} color={color} />
          ),
        }}
      />
    </Tabs>
  );
}

const styles = StyleSheet.create({
  titleRow: { flexDirection: "row", alignItems: "center", gap: Spacing.space10 },
  logoBox: {
    width: Spacing.spaceXl,
    height: Spacing.spaceXl,
    borderRadius: BorderRadius.lg,
    backgroundColor: Colors.primaryFixed,
    alignItems: "center",
    justifyContent: "center",
  },
  titleText: {
    ...FontSize.headlineSm,
    fontWeight: "600",
    color: Colors.onSurface,
  },
  menu: { marginRight: Spacing.spaceSm, minWidth: Layout.touchTarget, minHeight: Layout.touchTarget, alignItems: "center", justifyContent: "center" },
});
