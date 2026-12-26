// One topic's circuit: its cards in a strip per verdict, their gates, and the way to CORE. The ground grows with
// the cards; a box never gets smaller than its text allows.
import type { ReactNode } from "react";
import { Canvas, arrow, chip, dark, green, grey, levelColour, levelOf, placed, square, through, verdictColour, verdicts, type Drawing, type LooseFoot, type Rect } from "./canvas.ts";
import { halfScale, valid, verdictWord, type Card, type World } from "./data.ts";
import { links } from "./overview.tsx";
import { core, sourceFeet } from "./parts.tsx";

const x0 = 112, y0 = 94, left = 86;

export function circuit(world: World, topic: string): Drawing {
  const canvas = new Canvas();
  const boxes: ReactNode[] = [];
  const all = world.cards.filter((c) => c.topic === topic);
  // A replaced card stands behind the one that replaced it.
  const behind = new Map<string, Card[]>();
  for (const card of all) for (const newer of card.replacedBy) behind.set(newer, [...(behind.get(newer) ?? []), card]);
  const shown = all.filter((c) => !c.replacedBy.length);

  const count = all.length;
  const [w, h, gapX, gapY, fontSize, textLines, fewColumns] = count <= 18 ? [190, 84, 16, 40, 15.5, 2, 3] : count <= 40 ? [170, 68, 18, 32, 14.5, 2, 4] : [142, 54, 14, 26, 14, 2, 5];
  const perPile = count > 150 ? 6 : 1;
  const strips = ([...verdicts.map((v) => [v, shown.filter((c) => c.verdict === v && valid(c))]), ["arsiv", shown.filter((c) => !valid(c))]] as [Card["verdict"] | "arsiv", Card[]][])
    .filter(([, cards]) => cards.length);
  const piles = strips.reduce((sum, [, cards]) => sum + Math.ceil(cards.length / perPile), 0);
  const columns = count <= 40 ? fewColumns : Math.max(5, Math.ceil(Math.sqrt(piles * 0.6)));
  const gateX = x0 + columns * w + (columns - 1) * gapX + 36, right = gateX + 132;

  /** Where a card's box meets the lines: its middle, its rail, its bottom, the box it stands in, its gate. */
  const meets = new Map<string, { middle: number; rail: number; bottom: number; box: string; gate: number | null }>();
  const gates: number[] = [];
  let y = y0, lastRail = 0;
  for (const [verdict, cards] of strips) {
    const archive = verdict === "arsiv", colour = archive ? grey : verdictColour[verdict];
    const groups = Array.from({ length: Math.ceil(cards.length / perPile) }, (_, i) => cards.slice(i * perPile, (i + 1) * perPile));
    const start = y;
    if (archive) y += 26;
    const gate = y + h / 2;
    for (let i = 0; i < Math.ceil(groups.length / columns); i++) {
      const rail = y + h + 13;
      lastRail = rail;
      canvas.line(archive ? dark : grey, 1.3, `M${left} ${rail}H${gateX - 18}`, archive ? "4 5" : "");
      groups.slice(i * columns, (i + 1) * columns).forEach((pile, j) => {
        const card = pile[0], older = behind.get(card.id) ?? [], x = x0 + j * (w + gapX);
        for (let z = Math.min(3, older.length + pile.length - 1); z > 0; z--) {
          canvas.line(grey, 1, `M${x + z * 4} ${y - (z - 1) * 4}V${y - z * 4}H${x + w + z * 4}V${y + h - z * 4}H${x + w + (z - 1) * 4}`);
        }
        canvas.line(colour, 1.4, `M${x + w / 2} ${rail}V${y + h}`);
        canvas.fill(colour, square(x + w / 2 - 3, rail - 3, 6));
        for (const c of [...pile, ...older, ...pile.slice(1).flatMap((p) => behind.get(p.id) ?? [])]) {
          meets.set(c.id, { middle: x + w / 2, rail, bottom: y + h, box: card.id, gate: archive ? null : gate });
        }
        const m = w > 170 && pile.length === 1 ? card.measures.find((d) => d.value !== null) : undefined;
        if (m) {
          const half = halfScale([m]), at = (v: number) => +(x + 14 + (w - 26) * (0.5 + 0.48 * (v - m.none) / half)).toFixed(1), line = y + h - 14;
          canvas.line(dark, 1, `M${x + 14} ${line}H${x + w - 12}`);
          canvas.line(grey, 1, `M${at(m.none)} ${line - 7}V${line + 7}`);
          if (m.interval) canvas.line(colour, 3, `M${at(m.interval[0])} ${line}H${at(m.interval[1])}`);
          const dot = square(at(m.value!) - 4, line - 4, 8);
          if (m.interval || m.standardError !== null) canvas.fill(colour, dot);
          else canvas.line(colour, 1.5, dot);
        }
        boxes.push(
          <button key={card.id} type="button" className={`kutu hcr v-${card.verdict}${archive ? " es" : ""}${pile.length > 1 ? " yig" : ""}`} id={"h-" + card.id}
            data-in={`olcum/${topic}/${card.id}`} title={card.sentence} style={{ "--yz": `${fontSize}px`, "--st": textLines, left: x, top: y, width: w, height: h }}>
            <b>{card.measures[0].name}</b>{pile.length > 1 && <span style={{ fontSize: 13 }}>+{pile.length - 1} arkada</span>}
          </button>,
        );
      });
      canvas.line(archive ? dark : colour, 1.6, `M${gateX - 18} ${rail}V${gate}`, archive ? "4 5" : "");
      y += h + gapY;
    }
    arrow(canvas, [[gateX - 18, gate], [gateX, gate]], { colour });
    boxes.push(<div key={"kapi-" + verdict} className="kapi" style={{ "--c": colour, left: gateX, top: gate - 25, width: 104 }}>{archive ? "arşiv" : verdictWord[verdict]}<small>{cards.length} kart</small></div>);
    if (archive) boxes.push(<span key="arsiv" className="baslik" style={{ left: x0, top: start - 2 }}>Kuralı eskiyenler: saklanır, CORE okumaz</span>);
    else gates.push(gate);
    y += 8;
  }

  const own = levelOf[world.branches.olcum];
  const middle = gates.length ? (gates[0] + gates.at(-1)!) / 2 : y / 2;
  const edge: Rect = [48, 40, right - 30, y - 22];
  const upper = edge[1] + 20, lower = edge[1] + edge[3] - 16;
  chip(canvas, ...edge);
  canvas.line(grey, 2, `M${left} ${upper}V${lastRail}`);
  for (const gate of gates) canvas.line(green, 1.6, `M${gateX + 104} ${gate}H${right}`);
  if (gates.length) {
    canvas.line(green, 2.4, `M${right} ${gates[0]}V${gates.at(-1)}`);
    arrow(canvas, [[right, middle], [right + 50, middle]], { colour: levelColour[own], width: 2, dashed: own < 2 });
    boxes.push(core(canvas, right + 80, middle));
  }

  const loose: LooseFoot[] = [
    ...sourceFeet(world, all, (c) => c.id),
    ...(gates.length ? [{
      side: "sag" as const, y: middle, level: own, name: "CORE'a giden hat", marks: all.filter(valid).map((c) => c.id),
      about: own === 2 ? "Bağlı. Yalnız geçerli kartların hükmü geçiyor, arşiv geçmiyor." : "Kuruluyor. Bitince yalnız geçerli kartların hükmü geçecek, arşiv geçmeyecek.",
    }] : []),
    ...links(world).filter((l) => l.topics.includes(topic)).map(({ topics, cards }): LooseFoot => {
      const other = topics.find((t) => t !== topic)!, here = cards.filter((id) => meets.has(id));
      return {
        side: "alt", level: 2, name: `${world.topics.get(other)} konusu`, marks: here, go: "olcum/" + other,
        about: here.length ? `Buradaki ${here.length} kart ondan söz ediyor.` : "Oradaki kartlar bu konudan söz ediyor.",
      };
    }),
  ];
  const feet = placed(loose, edge);
  for (const foot of feet) {
    const { side, level, x, y: fy } = foot;
    if (side === "sol") canvas.line(level ? grey : dark, 1, `M${x + 7} ${fy}H${left}`);
    if (side === "ust") canvas.line(level ? grey : dark, 1, `M${x} ${fy + 7}V${upper}`);
    if (side === "alt") canvas.line(grey, 1, `M${x} ${fy - 7}V${lower}`);
    const reached = foot.marks.flatMap((id) => meets.get(id) ?? []);
    foot.path = reached.map(({ middle: mid, rail, bottom, gate }) =>
      side === "sol" ? through([[x + 7, fy], [left, fy], [left, rail], [mid, rail], [mid, bottom]])
      : side === "ust" ? through([[x, fy + 7], [x, upper], [left, upper], [left, rail], [mid, rail], [mid, bottom]])
      : side === "alt" ? through([[mid, bottom], [mid, rail], [left, rail], [left, lower], [x, lower], [x, fy - 7]])
      : gate === null ? ""
      : through([[mid, bottom], [mid, rail], [gateX - 18, rail], [gateX - 18, gate], [gateX, gate]]) + through([[gateX + 104, gate], [right, gate], [right, middle], [right + 50, middle]]),
    ).join("");
    foot.marks = [...new Set(reached.map((m) => m.box))];
  }
  const rules = feet.filter((f) => f.side === "ust"), others = feet.filter((f) => f.side === "alt");
  if (rules.length) canvas.line(grey, 1.3, `M${left} ${upper}H${rules.at(-1)!.x}`);
  if (others.length) canvas.line(grey, 1, `M${others.at(-1)!.x} ${lower}H${left}V${lastRail}`);
  return {
    w: right + 122, h: edge[1] + edge[3] + 36, least: 0.84, ...(count > 18 && { scale: 1 }), lines: canvas.lines(), boxes, feet, legend: true,
    edges: ["kaynak belgeler", "CORE", "kurallar", others.length ? "öbür konular" : ""],
    note: `${behind.size ? "Arkasında kutu duran kart, aynı bilginin yenisidir. " : ""}Bir karta bas: kartın sayfası açılır.`,
  };
}
