import type { ReelWord } from "@/services/reels";

export function prepareMappings(words: ReelWord[] = []) {
  return words.map(({ english, romanized, local }, index) => ({
    key: String(index),
    cells: [english, romanized, local].map(text => text.normalize("NFC")),
  }));
}

export function searchMappings(rows: ReturnType<typeof prepareMappings>, query: string) {
  const term = query.trim().normalize("NFC");
  if (!term) return { rows, pattern: null };

  // Capture literal matches for split(). Without the global flag, test() is stateless.
  const literal = term.replace(/[.*+?^$(){}|[\]\\]/g, "\\$&");
  const pattern = new RegExp("(" + literal + ")", "iu");
  return {
    rows: rows.filter(row => row.cells.some(text => pattern.test(text))),
    pattern,
  };
}
