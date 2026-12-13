import { Colors } from "@/constants/theme";
import { useReelLlmOutput } from "@/hooks/useReelLlmOutput";
import { useProcessedReel } from "@/hooks/useReels";
import styles from "@/styles/language-mapping";
import { prepareMappings, searchMappings } from "@/utils/mappingSearch";
import { validShortcode } from "@/utils/reelValidation";
import { Ionicons } from "@expo/vector-icons";
import { router, useLocalSearchParams } from "expo-router";
import { useMemo, useState } from "react";
import { FlatList, Pressable, Text, TextInput, View } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

function highlightText(text: string, pattern: RegExp | null) {
  if (!text) return "—";
  if (!pattern) return text;
  return text.split(pattern).map((part, index) =>
    index % 2 ? <Text key={index} style={styles.match}>{part}</Text> : part
  );
}

export default function LanguageMappingScreen() {
  const params = useLocalSearchParams<{
    shortcode?: string | string[];
    source?: string | string[];
  }>();
  const shortcode = Array.isArray(params.shortcode) ? params.shortcode[0] : params.shortcode;
  const source = Array.isArray(params.source) ? params.source[0] : params.source;
  const reelId = shortcode && validShortcode(shortcode) ? shortcode : "";
  // Observe the player's cached response (including an in-flight request), without
  // starting another processing request when this screen opens.
  const processed = useProcessedReel(reelId, source, false);
  const history = useReelLlmOutput(reelId, false);
  const { data, isFetching } = source === "history" ? history : processed;
  const language = data?.video?.language || "Original language";
  const [searchOpen, setSearchOpen] = useState(false);
  const [query, setQuery] = useState("");
  const vocabulary = data?.vocabulary;
  const mappings = useMemo(() => prepareMappings(vocabulary), [vocabulary]);
  const { rows, pattern } = useMemo(() => searchMappings(mappings, query), [mappings, query]);

  return (
    <SafeAreaView style={styles.screen}>
      <View style={styles.content}>
        <View style={styles.toolbar}>
          <Pressable
            style={styles.back}
            accessibilityRole="button"
            accessibilityLabel="Go back"
            onPress={() => router.canGoBack() ? router.back() : router.replace("/(tabs)")}
          >
            <Ionicons name="arrow-back" size={24} color={Colors.onPrimary} />
          </Pressable>
          <Text style={styles.title} accessibilityRole="header">Language Mapping</Text>
          <Pressable
            style={styles.searchButton}
            accessibilityRole="button"
            accessibilityLabel={searchOpen ? "Close search" : "Search mappings"}
            accessibilityState={{ expanded: searchOpen }}
            onPress={() => {
              setSearchOpen(!searchOpen);
              setQuery("");
            }}
          >
            <Ionicons name={searchOpen ? "close" : "search"} size={24} color={Colors.onPrimary} />
          </Pressable>
        </View>
        {searchOpen && (
          <View style={styles.searchBar}>
            <TextInput
              style={styles.searchInput}
              accessibilityLabel="Search all three columns"
              placeholder="Search all three columns"
              placeholderTextColor={Colors.darkGrayPrimary}
              autoFocus
              autoCorrect={false}
              autoCapitalize="none"
              returnKeyType="search"
              value={query}
              onChangeText={setQuery}
            />
            {query.length > 0 && (
              <Pressable
                style={styles.searchButton}
                accessibilityRole="button"
                accessibilityLabel="Clear search"
                onPress={() => setQuery("")}
              >
                <Ionicons name="close-circle" size={21} color={Colors.mediaMuted} />
              </Pressable>
            )}
          </View>
        )}
        <View style={styles.header}>
          <Text style={[styles.cell, styles.heading]}>English</Text>
          <Text style={[styles.cell, styles.divider, styles.heading]}>Romanized{"\n"}{language}</Text>
          <Text style={[styles.cell, styles.divider, styles.heading]}>{language}</Text>
        </View>
        <FlatList
          data={rows}
          automaticallyAdjustKeyboardInsets
          keyboardDismissMode="on-drag"
          renderItem={({ item }) => (
            <View style={[styles.row, pattern && styles.matchedRow]}>
              {item.cells.map((text, index) => (
                <Text key={index} style={[styles.cell, index > 0 && styles.divider]}>
                  {highlightText(text, pattern)}
                </Text>
              ))}
            </View>
          )}
          ListEmptyComponent={
            <Text style={styles.empty} accessibilityLiveRegion="polite">
              {mappings.length > 0 ? "No matches found" :
                isFetching ? "Loading word mappings…" : "No word mappings available."}
            </Text>
          }
          contentContainerStyle={styles.list}
        />
      </View>
    </SafeAreaView>
  );
}
