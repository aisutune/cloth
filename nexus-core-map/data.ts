// The cards as the drawings and the card page read them: short words, one difference per measurement, Turkish text.
import type { MeasureV2, MemoryMap } from "../../../contracts/schemas.ts";
import type { Verdict } from "./canvas.ts";

/** One measurement's difference. `none` is the value that means "no difference". */
export type Difference = {
  verdict: Verdict; value: number | null; none: number; unit: string;
  interval: [number, number] | null; standardError: number | null;
};
export type Card = Omit<MemoryMap["cards"][number], "symbols" | "timeframes" | "measures"> & {
  symbols: string[];
  timeframes: string[];
  measures: (Difference & { name: string; sources: string[] })[];
};
export type World = Omit<MemoryMap, "topics" | "cards" | "rules" | "branches"> & {
  /** Names by id, in the order the records list them. */
  topics: Map<string, string>;
  cards: Card[];
  rules: Map<string, { note: string; until: string | null }>;
  branches: Record<MemoryMap["branches"][number]["id"], MemoryMap["branches"][number]["state"]>;
};

export const verdictWord: Record<Verdict, string> = { tuttu: "tuttu", tutmadi: "tutmadı", belirsiz: "belirsiz", betimleyici: "yalnız sayıldı" };
const timeframeWord: Record<string, string> = {
  "1m": "1 dk", "5m": "5 dk", "15m": "15 dk", "30m": "30 dk", "1h": "1 sa", "4h": "4 sa", "1d": "günlük", "1w": "haftalık", "1M": "aylık",
};
export const symbolWords = (symbols: string[]) => symbols.map((s) => s.replace(/USDT$/, ""));
export const timeframeWords = (timeframes: string[]) => timeframes.map((t) => timeframeWord[t] ?? t);
/** The unit without its explanation in brackets. */
const unitWord = (unit: string | null) => {
  const short = (unit ?? "").replace(/ \(.*/, "");
  return short === "ayrılan sayım" ? "sayım" : short;
};

export const differenceOf = (m: Pick<MeasureV2, "verdict" | "comparison">): Difference => ({
  verdict: m.verdict, value: m.comparison?.difference ?? null, none: m.comparison?.noDifference ?? 0, unit: unitWord(m.comparison?.unit ?? null),
  interval: m.comparison?.interval ? [m.comparison.interval.low, m.comparison.interval.high] : null,
  standardError: m.comparison?.standardError ?? null,
});

export const worldOf = (map: MemoryMap): World => ({
  ...map,
  topics: new Map(map.topics.map((t) => [t.id, t.name])),
  cards: map.cards.map((c) => ({
    ...c, symbols: symbolWords(c.symbols), timeframes: timeframeWords(c.timeframes),
    measures: c.measures.map((m) => ({
      name: m.name, sources: m.sources, verdict: c.verdict, value: m.difference, none: m.noDifference ?? 0,
      unit: unitWord(m.unit), interval: m.interval, standardError: m.standardError,
    })),
  })),
  rules: new Map(map.rules.map((r) => [r.id, r])),
  branches: Object.fromEntries(map.branches.map((b) => [b.id, b.state])) as World["branches"],
});

export const valid = (card: Pick<Card, "status">) => card.status === "yururlukte";
/** Cards in force come first; the rest keep their order. */
export const validFirst = (a: Card, b: Card) => Number(valid(b)) - Number(valid(a));

/** Half the width of a unit's usual scale, so that a small difference also looks small. */
const usual: Record<string, number> = { puan: 8, ATR: 0.4, "yüzde": 1.2, R: 0.4, kat: 1, "sayım": 80 };
export function halfScale(list: Difference[]) {
  let half = usual[list[0].unit] ?? 0;
  for (const m of list) {
    if (m.value === null) continue;
    for (const v of [m.value, ...(m.interval ?? [])]) half = Math.max(half, Math.abs(v - m.none) * 1.05);
  }
  return half || 1;
}

const months = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"];
/** Turkey's clock, UTC+3 all year. */
const turkey = (time: string) => new Date(Date.parse(time) + 3 * 3600000);
export const longDay = (time: string) => `${turkey(time).getUTCDate()} ${months[turkey(time).getUTCMonth()]} ${turkey(time).getUTCFullYear()}`;
export const shortDay = (time: string) => turkey(time).toISOString().slice(0, 10).split("-").reverse().join(".");
export const clock = (time: string) => turkey(time).toISOString().slice(11, 16);
export const number = (value: number, digits = 2) => value.toLocaleString("tr-TR", { maximumFractionDigits: digits }).replace("-", "−");
export const capital = (text: string) => text[0].toLocaleUpperCase("tr") + text.slice(1);

const places: Record<string, string> = { kasa: "Kasa", "nexus-labs": "Nexus Labs", "obsidian-nexus-ui": "Nexus UI" };
/** "kasa:formasyon/fvg/olcum.md" → "Kasa: fvg / olcum". */
export function documentName(path: string) {
  const [place, file] = path.split(":");
  return `${places[place] ?? place}: ${file.split("/").slice(-2).join(" / ").replace(/\.(md|ts)$/, "")}`;
}
