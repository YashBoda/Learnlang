import {
  HistoryReelCard,
  languageLabel,
  type Reel,
} from "@/components/reelCard";
import { Button } from "@/components/ui/Button";
import { Colors, Spacing } from "@/constants/theme";
import { useReelHistory } from "@/hooks/useReels";
import styles from "@/styles/history";
import { Ionicons } from "@expo/vector-icons";
import { useRouter } from "expo-router";
import { useCallback, useMemo, useState } from "react";
import {
  ActivityIndicator,
  Alert,
  FlatList,
  Pressable,
  RefreshControl,
  ScrollView,
  Text,
  TextInput,
  View,
} from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

// Internal: remember each reel's position in the server response so we have
// a stable key and a "Recent" sort without a timestamp.
type ReelItem = Reel & { _index: number };

type SortKey = "recent" | "likes" | "channel";

const SORT_OPTIONS: {
  key: SortKey;
  label: string;
  icon: keyof typeof Ionicons.glyphMap;
}[] = [
  { key: "recent", label: "Recent", icon: "time-outline" },
  { key: "likes", label: "Most liked", icon: "heart-outline" },
  { key: "channel", label: "Channel A–Z", icon: "text-outline" },
];

/* ---------------------------------------------------------------------------
 * Screen
 * Pass `reels` from your store / query. `onRefresh` is optional.
 * ------------------------------------------------------------------------- */
type Props = {
  /** Must be ordered newest-first by the server; "Recent" relies on that order. */
  reels?: Reel[];
  onOpenReel?: (reel: Reel) => void;
  loading?: boolean;
  onRefresh?: () => void | Promise<void>;
};

export default function HistoryScreen({
  reels: suppliedReels,
  loading = false,
  onRefresh,
  onOpenReel,
}: Props) {
  const history = useReelHistory();
  const router = useRouter();
  const reels = suppliedReels ?? history.data ?? EMPTY_REELS;
  const openReel = (reel: Reel) => {
    const pending = reel.is_processed === false;
    const open = () => {
      if (onOpenReel) return onOpenReel(reel);
      router.push({
        pathname: "/reel-player",
        params: { shortcode: reel.shortcode, source: pending ? "pending" : "history" },
      });
    };
    if (!pending) return open();
    Alert.alert("Processing pending", "This reel hasn't been processed yet.", [
      { text: "Cancel", style: "cancel" },
      { text: "Try to process", onPress: open },
    ]);
  };
  const [query, setQuery] = useState("");
  const [sort, setSort] = useState<SortKey>("recent");
  const [language, setLanguage] = useState<string | null>(null);
  const [refreshing, setRefreshing] = useState(false);

  const items: ReelItem[] = useMemo(
    () => reels.map((r, i) => ({ ...r, _index: i })),
    [reels],
  );

  // Languages that actually exist in the user's data (no dead filters).
  const languages = useMemo(
    () => Array.from(new Set(items.map((r) => r.language).filter(Boolean))).sort(),
    [items],
  );

  const data = useMemo(() => {
    const q = query.trim().toLowerCase();

    const filtered = items.filter((r) => {
      if (language && r.language !== language) return false;
      if (!q) return true;
      return (
        (r.description ?? "").toLowerCase().includes(q) ||
        (r.channel ?? "").toLowerCase().includes(q)
      );
    });

    return [...filtered].sort((a, b) => {
      switch (sort) {
        case "likes":
          return (b.like_count ?? 0) - (a.like_count ?? 0);
        case "channel": {
          // Null channels sink to the bottom.
          if (!a.channel && !b.channel) return 0;
          if (!a.channel) return 1;
          if (!b.channel) return -1;
          return a.channel.localeCompare(b.channel);
        }
        default:
          return a._index - b._index; // server order, newest first
      }
    });
  }, [items, query, sort, language]);

  const hasActiveFilters = !!query.trim() || !!language;

  const clearFilters = () => {
    setQuery("");
    setLanguage(null);
  };

  const handleRefresh = useCallback(async () => {
    setRefreshing(true);
    try {
      if (onRefresh) await onRefresh();
      else {
        const result = await history.refetch();
        if (result.error) throw result.error;
      }
    } catch {
      Alert.alert(
        "Could not refresh",
        "Please check your connection and try again.",
      );
    } finally {
      setRefreshing(false);
    }
  }, [onRefresh, history]);

  const header = (
    <View>
      <View style={styles.titleRow}>
        <Text style={styles.title}>History</Text>
        <Text style={styles.count}>
          {data.length} {data.length === 1 ? "reel" : "reels"}
        </Text>
      </View>

      {/* Search */}
      <View style={styles.searchBox}>
        <Ionicons name="search" size={18} color={Colors.outline} />
        <TextInput
          accessibilityLabel="Search reel history"
          value={query}
          onChangeText={setQuery}
          placeholder="Search by channel or description"
          placeholderTextColor={Colors.outline}
          style={styles.searchInput}
          returnKeyType="search"
          autoCorrect={false}
        />
        {query.length > 0 && (
          <Pressable
            accessibilityRole="button"
            accessibilityLabel="Clear search"
            hitSlop={Spacing.space12}
            onPress={() => setQuery("")}
          >
            <Ionicons name="close-circle" size={18} color={Colors.outline} />
          </Pressable>
        )}
      </View>

      {/* Sort */}
      <View style={styles.segment}>
        {SORT_OPTIONS.map((opt) => {
          const active = sort === opt.key;
          return (
            <Pressable
              accessibilityRole="button"
              accessibilityState={{ selected: active }}
              key={opt.key}
              onPress={() => setSort(opt.key)}
              style={[styles.segmentItem, active && styles.segmentItemActive]}
            >
              <Ionicons
                name={opt.icon}
                size={14}
                color={active ? Colors.onPrimary : Colors.onSurfaceVariant}
              />
              <Text
                style={[styles.segmentText, active && styles.segmentTextActive]}
              >
                {opt.label}
              </Text>
            </Pressable>
          );
        })}
      </View>

      {/* Language filter */}
      {languages.length > 1 && (
        <ScrollView
          horizontal
          showsHorizontalScrollIndicator={false}
          contentContainerStyle={styles.chipRow}
        >
          <Chip
            label="All languages"
            active={language === null}
            onPress={() => setLanguage(null)}
          />
          {languages.map((lang) => (
            <Chip
              key={lang}
              label={languageLabel(lang)}
              active={language === lang}
              onPress={() => setLanguage(language === lang ? null : lang)}
            />
          ))}
        </ScrollView>
      )}
    </View>
  );

  return (
    <SafeAreaView style={styles.container} edges={["top", "left", "right"]}>
      <FlatList
        data={data}
        keyExtractor={(item) => item.shortcode ?? String(item._index)}
        renderItem={({ item }) => (
          <HistoryReelCard reel={item} onPress={openReel} />
        )}
        ListHeaderComponent={header}
        ItemSeparatorComponent={() => (
          <View style={{ height: Spacing.space12 }} />
        )}
        contentContainerStyle={styles.listContent}
        keyboardShouldPersistTaps="handled"
        keyboardDismissMode="on-drag"
        showsVerticalScrollIndicator={false}
        refreshControl={
          onRefresh || suppliedReels === undefined ? (
            <RefreshControl
              refreshing={refreshing || loading}
              onRefresh={handleRefresh}
              tintColor={Colors.primary}
              colors={[Colors.primary]}
            />
          ) : undefined
        }
        ListEmptyComponent={
          <View style={styles.empty}>
            {suppliedReels === undefined && history.isPending && (
              <ActivityIndicator color={Colors.primary} />
            )}
            <View style={styles.emptyIcon}>
              <Ionicons
                name={hasActiveFilters ? "search-outline" : "film-outline"}
                size={30}
                color={Colors.primary}
              />
            </View>
            <Text style={styles.emptyTitle}>
              {suppliedReels === undefined && history.isError
                ? "Could not load history"
                : suppliedReels === undefined && history.isPending
                  ? "Loading reels…"
                  : hasActiveFilters
                    ? "No reels match your filters"
                    : "No reels yet"}
            </Text>
            <Text style={styles.emptyText}>
              {suppliedReels === undefined && history.isError
                ? "Pull down to retry."
                : hasActiveFilters
                  ? "Try a different search or clear the filters."
                  : "Your processed reels will appear here."}
            </Text>
            {hasActiveFilters && (
              <Button
                label="Clear filters"
                onPress={clearFilters}
                style={styles.clearBtn}
              />
            )}
          </View>
        }
      />
    </SafeAreaView>
  );
}

function Chip({
  label,
  active,
  onPress,
}: {
  label: string;
  active: boolean;
  onPress: () => void;
}) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityState={{ selected: active }}
      onPress={onPress}
      style={[styles.chip, active && styles.chipActive]}
    >
      <Text style={[styles.chipText, active && styles.chipTextActive]}>
        {label}
      </Text>
    </Pressable>
  );
}

/* ---------------------------------------------------------------------------
 * Styles
 * ------------------------------------------------------------------------- */

const EMPTY_REELS: Reel[] = [];
