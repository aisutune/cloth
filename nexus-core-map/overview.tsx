// The map: CORE in the middle, its branches around it, the measurement ledger's topics below.
import type { ReactNode } from "react";
import { branches, type BranchId } from "./branches.ts";
import { Canvas, arrow, chip, dark, green, grey, levelColour, levelOf, placed, square, through, verdictColour, type Drawing, type Level, type LooseFoot, type Point } from "./canvas.ts";
import { valid, validFirst, type World } from "./data.ts";
import { more } from "./parts.tsx";

/** Every branch's place, the words under its name and what it gives CORE. */
const spots: Record<BranchId, { x: number; y: number; waiting: string; gives: string }> = {
  grafik: { x: 200, y: 140, waiting: "sınavını bekliyor", gives: "kanıt" },
  haber: { x: 560, y: 112, waiting: "sınavını bekliyor", gives: "olay" },
  strateji: { x: 920, y: 140, waiting: "kayıt yok", gives: "işlem" },
  masan: { x: 150, y: 292, waiting: "sırada", gives: "karar" },
  akis: { x: 200, y: 440, waiting: "sırada", gives: "sayı" },
  yeni: { x: 960, y: 335, waiting: "boş yuva", gives: "" },
  olcum: { x: 560, y: 596, waiting: "", gives: "hüküm" },
};
const labels: [BranchId, number, number][] = [["grafik", 360, 140], ["haber", 560, 180], ["strateji", 760, 140], ["masan", 310, 292], ["akis", 330, 414], ["olcum", 560, 504]];

/** The topics' places around the ledger. One that is in neither list joins the outer ring. */
const outer = ["mevsim", "strateji", "giris-atolyesi", "gecisler", "order-block", "durum", "onceki-seviye", "olay-sayimi"];
const inner: Record<string, number> = { senaryo: 14.6, sikisma: 39.7, hacim: 66, killzone: 114, ote: 140.3, fvg: 165.4 };

export function topicPlaces(topics: string[]): Map<string, Point> {
  const extra = topics.filter((t) => !outer.includes(t) && !Object.hasOwn(inner, t));
  const ring = [...outer, ...extra];
  const step = extra.length ? 176 / (ring.length - 1) : 25.14;
  const at = (degrees: number, a: number, b: number): Point => {
    const angle = degrees * Math.PI / 180;
    return [560 + a * Math.cos(angle), 596 + 8 + b * Math.sin(angle)];
  };
  return new Map([
    ...ring.map((t, i): [string, Point] => [t, at(2 + i * step, 395, 255)]),
    ...Object.entries(inner).map(([t, degrees]): [string, Point] => [t, at(degrees, 236, 158)]),
  ].filter(([t]) => topics.includes(t)));
}

/** Pairs of topics whose cards speak of each other, with those cards. */
export function links(world: World) {
  const pairs = new Map<string, string[]>();
  for (const card of world.cards) for (const topic of card.about) {
    const pair = [topic, card.topic].sort().join("|");
    pairs.set(pair, [...(pairs.get(pair) ?? []), card.id]);
  }
  return [...pairs].map(([pair, cards]) => ({ topics: pair.split("|") as [string, string], cards }));
}

const stateWord: Record<Level, string> = { 2: "bağlı", 1: "kuruluyor", 0: "", [-1]: "" };
const lineText: Record<Level, string> = {
  2: "Bağlı. CORE cevap verirken bu kayıtları okuyor.",
  1: "Kuruluyor. İşlemler ve o anki grafik kaydediliyor, ama CORE cevap verirken onları henüz okumuyor.",
  0: "Henüz bağlı değil.",
  [-1]: "Yeni bir dal buraya takılır, CORE'a dokunulmaz.",
};

export function overview(world: World): Drawing {
  const canvas = new Canvas();
  const boxes: ReactNode[] = [];
  const cx = 560, cy = 335, size = 208, top = cy - size / 2, bottom = cy + size / 2, left = cx - size / 2, right = cx + size / 2;
  const levels = Object.fromEntries(Object.keys(spots).map((id) => [id, id === "yeni" ? -1 : levelOf[world.branches[id as Exclude<BranchId, "yeni">]]])) as Record<BranchId, Level>;

  // CORE: a square per card, those in force first. The row behind its name stays empty; what does not fit is counted at the end.
  chip(canvas, left, top, size, size);
  const inside = 150, columns = 11, rows = 9;
  const cards = [...world.cards].sort(validFirst), room = columns * (rows - 1), shown = cards.length > room ? room - 3 : room;
  for (let i = 0; i < shown; i++) {
    const card = cards.at(i), line = Math.floor(i / columns), row = line < 4 ? line : line + 1;
    canvas.fill(card ? (valid(card) ? verdictColour[card.verdict] : dark) : "#161b18",
      square(cx - inside / 2 + (i % columns) * inside / columns + 1.5, cy - inside / 2 + row * inside / rows + 2.5, inside / columns - 3, inside / rows - 5));
  }

  // CORE's feet and the lines that reach them.
  const lines: Record<BranchId, Point[]> = {
    grafik: [[234, 140], [490, 140], [490, top - 20]], haber: [[560, 146], [560, top - 20]], strateji: [[886, 140], [630, 140], [630, top - 20]],
    masan: [[184, 292], [left - 20, 292]], akis: [[234, 440], [330, 440], [330, 385], [left - 20, 385]], yeni: [[926, 335], [right + 20, 335]],
    olcum: [[560, 546], [560, bottom + 20]],
  };
  const foot = (id: BranchId | null, side: LooseFoot["side"], x: number, y: number): LooseFoot => {
    const level = id ? levels[id] : -1;
    return {
      side, x, y, level, name: !id || id === "yeni" ? "Boş ayak" : `${branches[id].name} hattı`,
      about: id === "olcum" && level === 1 ? "Kartlar hazır, ama CORE cevap verirken onları henüz okumuyor. Bu hat son adımda kurulacak." : lineText[level],
      marks: id ? [id] : [], path: id ? through(lines[id]) : "",
    };
  };
  const feet = [
    foot("grafik", "ust", 490, top - 13), foot("haber", "ust", 560, top - 13), foot("strateji", "ust", 630, top - 13),
    foot("masan", "sol", left - 13, 292), foot("akis", "sol", left - 13, 385), foot("olcum", "alt", 560, bottom + 13),
    foot(null, "sag", right + 13, 285), foot("yeni", "sag", right + 13, 335), foot(null, "sag", right + 13, 385),
  ];
  for (const { side, level, x = 0, y = 0 } of feet) {
    canvas.line(level === -1 ? grey : levelColour[level], 1.2,
      side === "ust" ? `M${x} ${top - 6}V${top}` : side === "alt" ? `M${x} ${bottom}V${bottom + 6}` : side === "sol" ? `M${left - 6} ${y}H${left}` : `M${right} ${y}H${right + 6}`);
  }
  for (const [id, points] of Object.entries(lines) as [BranchId, Point[]][]) {
    const level = levels[id];
    arrow(canvas, points, { colour: level > 0 ? levelColour[level] : grey, width: level === 2 ? 3 : 1.4, dashed: level < 2, head: id !== "yeni" });
  }
  for (const [id, x, y] of labels) boxes.push(<span key={"et-" + id} className="et" style={{ left: x, top: y }}>{spots[id].gives}</span>);

  // The ledger's topics: a circle each, with a small square per card around it.
  const { x: ox, y: oy } = spots.olcum;
  const cardsOf = new Map([...world.topics.keys()].map((t) => [t, world.cards.filter((c) => c.topic === t)] as const).filter(([, list]) => list.length));
  const places = topicPlaces([...cardsOf.keys()]);
  const text = ([x, y]: Point) => `${x.toFixed(1)} ${y.toFixed(1)}`;
  for (const place of places.values()) canvas.line(dark, 1.2, `M${ox} ${oy}L${text(place)}`);
  for (const { topics } of links(world)) {
    const [a, b] = topics.map((t) => places.get(t));
    if (!a || !b) continue;
    const mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2;
    canvas.line(grey, 1.2, `M${text(a)}Q${text([mx + (ox - mx) * 0.3, my + (oy - my) * 0.3])} ${text(b)}`, "2 4");
  }
  for (const [topic, [x, y]] of places) {
    const list = cardsOf.get(topic)!, name = world.topics.get(topic)!;
    const r = 10 + Math.sqrt(list.length) * 2.2, ring = r + 11;
    list.forEach((card, i) => {
      const a = i / list.length * 6.283 - 1.57;
      canvas.fill(valid(card) ? verdictColour[card.verdict] : dark, square(+(x + ring * Math.cos(a) - 3).toFixed(1), +(y + ring * Math.sin(a) - 3).toFixed(1), 6));
    });
    boxes.push(
      <button key={"konu-" + topic} type="button" className="dgm" data-in={"olcum/" + topic} aria-label={`${name}, ${list.length} kart`}
        style={{ "--c": green, left: x - r, top: y - r, width: 2 * r, height: 2 * r }} />,
      <span key={"ad-" + topic} className="ad" style={{ left: x, top: y + ring + 7 }}>{name}</span>,
    );
  }

  // The branches themselves.
  for (const id of Object.keys(spots) as BranchId[]) {
    const { x, y, waiting } = spots[id], ledger = id === "olcum", r = ledger ? 50 : 34, level = levels[id];
    boxes.push(
      <button key={"dal-" + id} type="button" className="dgm" id={"h-" + id} data-in={id} aria-label={branches[id].name + (ledger ? `, ${world.cards.length} kart` : "")}
        style={{ "--c": ledger ? (world.cards.length ? green : grey) : level > 0 ? levelColour[level] : grey, left: x - r, top: y - r, width: 2 * r, height: 2 * r }}>
        {ledger ? <b>{world.cards.length}</b>
          : <svg viewBox="0 0 24 24" width="28" height="28" fill="none" stroke="#f1f5f2" strokeWidth="1.5"><path d={branches[id].sign} /></svg>}
      </button>,
      ledger ? <span key={"dal-ad-" + id} className="ad ana" style={{ left: x - 138, top: y - 64 }}>{branches[id].name}</span>
        : <span key={"dal-ad-" + id} className="ad ana" style={{ left: x, top: id === "haber" ? y - r - 54 : y + r + 4 }}>{branches[id].name}<small>{stateWord[level] || waiting}</small></span>,
    );
  }
  boxes.push(
    <button key="core" type="button" className="dgm kare" data-in="core" aria-label="CORE'un içi" style={{ left: left + 14, top: top + 14, width: size - 28, height: size - 28 }} />,
    <span key="core-ad" className="ad" style={{ left: cx, top: cy - 15, font: "600 25px/30px var(--mono)", letterSpacing: ".06em" }}>CORE</span>,
  );
  if (cards.length > shown) boxes.push(more("fazla", cx + inside / 2 - 1.5 * inside / columns, cy + inside / 2 - inside / rows, cards.length - shown));
  return {
    w: 1120, h: 940, whole: true, lines: canvas.lines(), boxes, feet: placed(feet, [left, top, size, size]), legend: true,
    note: "Ortadaki işlemci CORE, içindeki her kare bir kart. Konuların çevresindeki küçük kareler de o konunun kartları. Bir dala ya da konuya bas, içine gir. Noktalı ince çizgiler, birbirinden söz eden konuları bağlar.",
  };
}
