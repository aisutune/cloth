// The measurement ledger's floor plan: a block per topic, a cell per card.
import type { ReactNode } from "react";
import { Canvas, arrow, chip, dark, green, grey, levelColour, levelOf, placed, square, through, verdictColour, verdicts, white, type Drawing, type LooseFoot, type Point, type Rect } from "./canvas.ts";
import { valid, validFirst, type Card, type World } from "./data.ts";
import { core, more, sourceFeet } from "./parts.tsx";

const blockW = 206, gap = 20, blockH = 122, rowH = 166, x0 = 116, y0 = 106;
/** What a formation reader will look at once it is open. */
const forCharts = ["order-block", "fvg", "ote", "sikisma", "hacim", "killzone", "olay-sayimi", "gecisler", "durum", "onceki-seviye"];

export function floor(world: World): Drawing {
  const canvas = new Canvas();
  const boxes: ReactNode[] = [];
  const list = [...world.topics.keys()]
    .map((topic): [string, Card[]] => [topic, world.cards.filter((c) => c.topic === topic)
      .sort((a, b) => validFirst(a, b) || verdicts.indexOf(a.verdict) - verdicts.indexOf(b.verdict))])
    .filter(([, cards]) => cards.length)
    .sort((a, b) => b[1].length - a[1].length);

  // Four columns; a topic with many cards takes two. What is left of the last row waits for a new topic.
  type Block = { topic: string | null; cards: Card[]; x: number; w: number };
  const rows: Block[][] = [[]];
  let column = 0;
  for (const [topic, cards] of list) {
    const span = cards.length > 12 ? 2 : 1;
    if (column + span > 4) {
      column = 0;
      rows.push([]);
    }
    rows.at(-1)!.push({ topic, cards, x: x0 + column * (blockW + gap), w: span * blockW + (span - 1) * gap });
    column += span;
  }
  for (; column < 4; column++) rows.at(-1)!.push({ topic: null, cards: [], x: x0 + column * (blockW + gap), w: blockW });

  const right = x0 + 4 * blockW + 3 * gap + 26, left = x0 - 26;
  const edge: Rect = [58, 44, right - 26, rows.length * rowH + 66];
  const upper = edge[1] + 20, lower = edge[1] + edge[3] - 20;
  chip(canvas, ...edge);

  /** Where a topic's block meets the lines: its middle, the line above, its top, the line below, its bottom. */
  const meets = new Map<string, [middle: number, above: number, top: number, below: number, bottom: number]>();
  rows.forEach((row, i) => {
    const top = y0 + i * rowH, above = top - 15, below = top + blockH + 13;
    const first = row[0], last = row.filter((b) => b.topic).at(-1) ?? first;
    canvas.line(grey, 1.4, `M${left} ${above}H${last.x + last.w / 2}`);
    canvas.line(green, 1.4, `M${first.x + first.w / 2} ${below}H${right}`);
    for (const { topic, cards, x, w } of row) {
      if (!topic) {
        boxes.push(<div key={`yok-${i}-${x}`} className="kutu yok" style={{ left: x, top, width: w, height: blockH, display: "grid", placeContent: "center", textAlign: "center" }}><span>yeni konu<br />buraya gelir</span></div>);
        continue;
      }
      arrow(canvas, [[x + w / 2, above], [x + w / 2, top]]);
      canvas.line(green, 1.4, `M${x + w / 2} ${top + blockH}V${below}`);
      // Three lines of cells fit; the last cell counts what does not.
      const perLine = Math.floor((w - 22) / 39), cells = 3 * perLine, shown = cards.length > cells ? cells - 1 : cards.length;
      const cell = (j: number): Point => [x + 12 + (j % perLine) * 39, top + 42 + Math.floor(j / perLine) * 24];
      cards.slice(0, shown).forEach((card, j) => {
        const [cx, cy] = cell(j), colour = verdictColour[card.verdict];
        if (!valid(card)) canvas.line(dark, 1.2, square(cx, cy, 33, 17), "3 3");
        else if (card.verdict === "betimleyici") {
          canvas.line(white, 1.4, square(cx, cy, 33, 17));
          canvas.fill(white, square(cx + 13, cy + 6, 7, 5));
        } else if (card.verdict === "tutmadi") canvas.line(colour, 1.4, square(cx, cy, 33, 17));
        else canvas.fill(colour, square(cx, cy, 33, 17));
      });
      meets.set(topic, [x + w / 2, above, top, below, top + blockH]);
      boxes.push(
        <button key={topic} type="button" className="kutu blok" id={"h-" + topic} data-in={"olcum/" + topic} style={{ left: x, top, width: w, height: blockH }}>
          <b>{world.topics.get(topic)}<em>{cards.length}</em></b>
        </button>,
      );
      if (cards.length > shown) boxes.push(more("fazla-" + topic, cell(shown)[0] + 16.5, cell(shown)[1], cards.length - shown));
    }
  });

  const middle = y0 + rows.length * rowH / 2 - 20, firstTop = y0 - 15, lastTop = y0 + (rows.length - 1) * rowH;
  const own = levelOf[world.branches.olcum], strategy = levelOf[world.branches.strateji], chart = levelOf[world.branches.grafik];
  canvas.line(grey, 2, `M${left} ${upper}V${lastTop - 15}`);
  canvas.line(green, 2.4, `M${right} ${firstTop + 15 + blockH + 13}V${lastTop + blockH + 13}`);
  arrow(canvas, [[right, middle], [right + 62, middle]], { colour: levelColour[own], width: 2, dashed: own < 2 });
  boxes.push(core(canvas, right + 92, middle));

  const loose: LooseFoot[] = [
    ...sourceFeet(world, world.cards, (c) => c.topic),
    { side: "sag", y: middle, level: own, name: "CORE'a giden hat", about: own === 2 ? "Bağlı. Buradan yalnız geçerli kartların hükmü geçiyor." : "Kuruluyor. Bitince yalnız geçerli kartların hükmü buradan geçecek.", marks: [...meets.keys()] },
    {
      side: "alt", level: strategy, name: "Strateji dalı",
      about: strategy === 0 ? "Strateji dalında henüz kayıt yok." : `${strategy === 2 ? "Bağlı" : "Kuruluyor"}. Strateji dalı sınav sonucunu buradaki karttan gösteriyor.`,
      marks: ["strateji", "giris-atolyesi"],
    },
    { side: "alt", level: chart, name: "Grafik dalı", about: "Hacı bir formasyonu okurken bu ölçümlere bakacak.", marks: forCharts },
    { side: "alt", level: -1, name: "Boş ayak", about: "Yeni bir dal buraya bağlanabilir.", marks: [] },
  ];
  const feet = placed(loose.map((f) => ({ ...f, marks: f.marks.filter((t) => meets.has(t)) })), edge);
  for (const foot of feet) {
    const { side, level, x, y } = foot;
    if (side === "sol") canvas.line(level ? grey : dark, 1, `M${x + 7} ${y}H${left}`);
    if (side === "ust") canvas.line(level ? grey : dark, 1, `M${x} ${y + 7}V${upper}`);
    if (side === "alt" && level >= 0) canvas.line(levelColour[level], 1.2, `M${x} ${y - 7}V${lower}`);
    foot.path = foot.marks.map((topic) => {
      const [mid, above, top, below, bottom] = meets.get(topic)!;
      return side === "sol" ? through([[x + 7, y], [left, y], [left, above], [mid, above], [mid, top]])
        : side === "ust" ? through([[x, y + 7], [x, upper], [left, upper], [left, above], [mid, above], [mid, top]])
        : side === "alt" ? through([[mid, bottom], [mid, below], [right, below], [right, lower], [x, lower], [x, y - 7]])
        : through([[mid, bottom], [mid, below], [right, below], [right, middle], [right + 62, middle]]);
    }).join("");
  }
  const rules = feet.filter((f) => f.side === "ust"), others = feet.filter((f) => f.side === "alt" && f.level >= 0);
  if (rules.length) canvas.line(grey, 1.4, `M${left} ${upper}H${rules.at(-1)!.x}`);
  canvas.line(grey, 1.2, `M${others[0].x} ${lower}H${right}V${lastTop + blockH + 13}`);
  return {
    w: right + 136, h: edge[1] + edge[3] + 36, least: 0.7, whole: true, lines: canvas.lines(), boxes, feet, legend: true,
    edges: ["kaynak belgeler", "CORE", "kurallar", "öbür dallar"],
    note: "Her blok bir konu, içindeki her hücre bir kart. Kesikli hücreler eski bilgidir.",
  };
}
