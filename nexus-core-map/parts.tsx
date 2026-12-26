// Pieces several drawings share: CORE's box, the feet for documents and rules, a verdict's mark.
import { arrow, square, yellow, type Canvas, type LooseFoot, type Verdict } from "./canvas.ts";
import { documentName, shortDay, valid, type Card, type World } from "./data.ts";

export const Mark = ({ verdict, old }: { verdict: Verdict; old?: boolean }) => <i className={`h ${verdict}${old ? " eski" : ""}`} aria-hidden="true" />;

const coreFont = "600 15px/20px var(--mono)";
export function core(canvas: Canvas, x: number, y: number, size = 58) {
  canvas.line(yellow, 2, square(x - size / 2, y - size / 2, size));
  return <span key="core" className="ad" style={{ left: x, top: y - 10, font: coreFont }}>CORE</span>;
}
export { arrow };

/** Says how many more cards there are than places for them. */
export const more = (key: string, x: number, y: number, count: number) => (
  <span key={key} className="ad" style={{ left: x, top: y, font: "600 13px/17px var(--mono)" }}>+{count}</span>
);

/** A foot for every document the cards rest on and every rule they were measured with. `mark` names a card's box. */
export function sourceFeet(world: World, cards: Card[], mark: (card: Card) => string): LooseFoot[] {
  const group = (keys: (card: Card) => Iterable<string>) => {
    const groups = new Map<string, Card[]>();
    for (const card of cards) for (const key of keys(card)) groups.set(key, [...(groups.get(key) ?? []), card]);
    return [...groups];
  };
  const marks = (list: Card[]) => [...new Set(list.map(mark))];
  return [
    ...group((c) => new Set(c.measures.flatMap((m) => m.sources))).sort(([a], [b]) => (a < b ? -1 : 1)).map(([path, list]): LooseFoot => ({
      side: "sol", level: list.some(valid) ? 2 : 0, name: documentName(path),
      about: `Kaynak belge. ${list.length} kart buna dayanıyor.`, marks: marks(list),
    })),
    ...group((c) => [c.rule]).map(([id, list]): LooseFoot => {
      const { note, until } = world.rules.get(id)!;
      return {
        side: "ust", level: until ? 0 : 2, name: note,
        about: until ? `Kural. ${shortDay(until)} gününe kadar geçerliydi, ${list.length} eski kart buna bağlı.` : `Kural, yürürlükte. ${list.length} kart buna göre ölçüldü.`,
        marks: marks(list),
      };
    }),
  ];
}
