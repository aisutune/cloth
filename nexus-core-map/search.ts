// Searching the memory by the rule Core's own search uses: every word must begin a word of the record.
import { branches, type BranchId } from "./branches.ts";
import type { Verdict } from "./canvas.ts";
import { valid, validFirst, verdictWord, type World } from "./data.ts";
import { sourceFeet } from "./parts.tsx";

/** Turkish capitals, marks and the dotless ı make no difference. */
const words = (text: string) => text.normalize("NFC").toLocaleLowerCase("tr").normalize("NFD").replace(/[\u0300-\u036f]/g, "").replaceAll("ı", "i").match(/[\p{L}\p{N}]+/gu) ?? [];
const joined = (text: string) => " " + words(text).join(" ");

export const kinds = { Dal: 3, Konu: 4, Kart: 7, Kural: 3, Belge: 3 } as const;
export type Kind = keyof typeof kinds;
export type Entry = {
  kind: Kind;
  title: string;
  about: string;
  /** Where it opens: the parts of the address after "#/hafiza". */
  place: string[];
  verdict?: Verdict;
  old?: boolean;
  /** The foot to press there. */
  foot?: string;
};
type Indexed = Entry & { text: string; topic?: string; sentence?: string };

export function indexOf(world: World): Indexed[] {
  const count = (topic: string) => world.cards.filter((c) => c.topic === topic).length;
  const strategies = { bagli: "bağlı", kuruluyor: "kuruluyor", "bagli-degil": "henüz boş" }[world.branches.strateji];
  const ways = (id: BranchId) => (id === "olcum" ? `${world.cards.length} kart` : id === "strateji" ? strategies : "henüz boş");
  return [
    ...(Object.keys(branches) as BranchId[]).map((id): Indexed => ({ kind: "Dal", title: branches[id].name, about: ways(id), place: [id], text: joined(branches[id].name) })),
    ...[...world.topics].filter(([id]) => count(id)).map(([id, name]): Indexed => ({ kind: "Konu", title: name, about: `${count(id)} kart`, place: ["olcum", id], text: joined(name) })),
    ...[...world.cards].sort(validFirst).map((c): Indexed => {
      const topic = world.topics.get(c.topic)!;
      return {
        kind: "Kart", title: c.sentence, about: `${topic} · ${verdictWord[c.verdict]}${valid(c) ? "" : " · eski"}`, place: ["olcum", c.topic, c.id],
        verdict: c.verdict, old: !valid(c), topic: joined(topic), sentence: joined(c.sentence),
        text: joined([c.sentence, topic, verdictWord[c.verdict], ...c.symbols, ...c.timeframes, ...c.measures.map((m) => m.name)].join(" ")),
      };
    }),
    ...sourceFeet(world, world.cards, (c) => c.topic).map((f): Indexed => ({ kind: f.side === "ust" ? "Kural" : "Belge", title: f.name, about: f.about, place: ["olcum"], foot: f.name, text: joined(f.name) })),
  ];
}

/** What fits the question, kind by kind; cards in force come first, then those whose topic or sentence says it. Null for a question without a word. */
export function search(index: Indexed[], question: string): [Kind, Indexed[]][] | null {
  const asked = words(question);
  if (!asked.length) return null;
  const has = (text = "") => asked.every((word) => text.includes(" " + word));
  const rank = (e: Indexed) => (has(e.topic) ? 0 : has(e.sentence) ? 1 : 2);
  const found = index.filter((e) => has(e.text));
  return (Object.keys(kinds) as Kind[])
    .map((kind): [Kind, Indexed[]] => [kind, found.filter((e) => e.kind === kind).sort((a, b) => Number(!!a.old) - Number(!!b.old) || rank(a) - rank(b))])
    .filter(([, list]) => list.length);
}

/** The boxes that light up on the drawing: branches, topics, and cards with their topic. */
export const litBy = (found: [Kind, Entry[]][]) => new Set(found.flatMap(([kind, list]) =>
  list.flatMap(({ place }) => (kind === "Kart" ? [place.slice(0, 2).join("/"), place.join("/")] : kind === "Dal" || kind === "Konu" ? [place.join("/")] : []))));
