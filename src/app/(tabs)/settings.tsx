import { AppFeedback } from "@/components/AppFeedback";
import { Button } from "@/components/ui/Button";
import { Screen } from "@/components/ui/Screen";
import { SettingsSection } from "@/components/ui/SettingsSection";
import { Colors, FontSize } from "@/constants/theme";
import { useAuthContext } from "@/context/AuthContext";
import styles from "@/styles/settings";
import { Ionicons } from "@expo/vector-icons";
import { useState } from "react";
import { Alert, Image, KeyboardAvoidingView, Text, View } from "react-native";

export default function SettingsScreen() {
  const { isSignedIn, user, signOut, navigateToSignIn } = useAuthContext();
  const [loggingOut, setLoggingOut] = useState(false);
  const [failedAvatar, setFailedAvatar] = useState<string | null>(null);

  const confirmLogout = () => {
    if (!isSignedIn) {
      return;
    }

    Alert.alert(
      "Log out?",
      "Are you sure you want to log out of LearnLang?",
      [
        { text: "Cancel", style: "cancel" },
        { text: "Log out", style: "destructive", onPress: handleLogout },
      ],
      { cancelable: true },
    );
  };

  const handleLogout = async () => {
    setLoggingOut(true);
    try {
      // AuthProvider clears cached data when the session actually changes.
      await signOut();
    } catch {
      Alert.alert("Log out failed", "You are still signed in. Please try again.");
    } finally {
      setLoggingOut(false);
    }
  };

  const handleSignIn = () => {
    navigateToSignIn();
  };

  const email =
    typeof user?.primaryEmailAddress?.emailAddress === "string"
      ? user.primaryEmailAddress.emailAddress
      : undefined;

  const userName =
    typeof user?.firstName === "string" && typeof user?.lastName === "string"
      ? `${user.firstName} ${user.lastName}`.trim() || email || user.id
      : email || user?.id || "User";

  const avatarUrl = typeof user?.imageUrl === "string" ? user.imageUrl : null;
  const showAvatarImage = !!avatarUrl && failedAvatar !== avatarUrl;

  return (
    <KeyboardAvoidingView behavior="padding" style={{ flex: 1 }}>
    <Screen>
      <View style={styles.header}>
        <Text accessibilityRole="header" style={styles.title}>
          Settings
        </Text>
        <Text style={styles.subtitle}>Manage your LearnLang account.</Text>
      </View>

      <View style={styles.sections}>
        <SettingsSection title="Account">
          {isSignedIn ? (
            <View style={styles.profileCard}>
              <View style={styles.avatar}>
                {showAvatarImage ? (
                  <Image
                    source={{ uri: avatarUrl }}
                    style={styles.avatarImage}
                    resizeMode="cover"
                    accessibilityLabel="Profile picture"
                    onError={() => setFailedAvatar(avatarUrl)}
                  />
                ) : (
                  <Ionicons
                    name="person-outline"
                    size={FontSize.headlineLg.fontSize}
                    color={Colors.primary}
                  />
                )}
              </View>

              <View style={styles.profileDetails}>
                <Text style={styles.profileName} numberOfLines={2}>
                  {userName}
                </Text>
                {!!email && email !== userName && (
                  <Text style={styles.profileEmail} numberOfLines={2}>
                    {email}
                  </Text>
                )}
              </View>
            </View>
          ) : (
            <View style={styles.emptyCard}>
              <View style={styles.avatar}>
                <Ionicons
                  name="person-outline"
                  size={FontSize.headlineLg.fontSize}
                  color={Colors.primary}
                />
              </View>
              <Text style={styles.emptyTitle}>Not signed in</Text>
              <Text style={styles.emptySubtitle}>
                Sign in to manage your LearnLang account.
              </Text>
              <Button label="Sign In" icon="log-in-outline" onPress={handleSignIn} />
            </View>
          )}
        </SettingsSection>

        <SettingsSection title="Session">
          <Button
            label={loggingOut ? "Signing out…" : "Log Out"}
            icon="log-out-outline"
            variant="destructive"
            onPress={confirmLogout}
            loading={loggingOut}
            disabled={!isSignedIn}
          />
        </SettingsSection>
        {isSignedIn && <AppFeedback />}
      </View>
    </Screen>
    </KeyboardAvoidingView>
  );
}
