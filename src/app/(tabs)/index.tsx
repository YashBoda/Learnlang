import { Button } from "@/components/ui/Button";
import { Screen } from "@/components/ui/Screen";
import { Colors } from "@/constants/theme";
import styles from "@/styles/home";
import { Ionicons } from "@expo/vector-icons";
import { Alert, Linking, Text, View } from "react-native";

const STEPS = ["Share from Instagram", "Auto-transcribe", "Read captions"];

export default function HomeScreen() {
  const openInstagram = async () => {
    try {
      await Linking.openURL("instagram://");
    } catch {
      try {
        await Linking.openURL("https://www.instagram.com");
      } catch {
        Alert.alert("Could not open Instagram", "Open Instagram manually and share a Reel with LearnLang.");
      }
    }
  };

  // The native header and tab bar own vertical safe-area insets.
  return (
    <Screen edges={["left", "right"]}>
      <View style={styles.hero}>
        <View style={styles.iconBox}>
          <Ionicons name="language" size={34} color={Colors.primary} />
        </View>

        <Text style={styles.title}>Understand Reels in your language.</Text>
        <Text style={styles.subtitle}>
          Share an Instagram Reel and get synchronized captions.
        </Text>

        <Button label="Share a Reel" icon="share-social" onPress={openInstagram} />

        <View style={styles.supportRow}>
          <Ionicons
            name="play-circle-outline"
            size={14}
            color={Colors.onSurfaceVariant}
          />
          <Text style={styles.supportText}>
            Currently supports Instagram Reels
          </Text>
        </View>
      </View>

      <View style={styles.stepsCard}>
        {STEPS.map((label, i) => (
          <View key={label} style={styles.stepRow}>
            <View style={styles.stepBadge}>
              <Text style={styles.stepBadgeText}>{i + 1}</Text>
            </View>
            <Text style={styles.stepText}>{label}</Text>
          </View>
        ))}
      </View>
    </Screen>
  );
}
