// The four kinds of branch diagram share one sheet: boxes, the lines between them and the feet on the edge.
import type { ReactNode } from "react";
import { Canvas, arrow, chip, dark, grey, levelColour, placed, square, through, type Drawing, type LooseFoot, type Point, type Rect, type Side } from "./canvas.ts";

type End = "left" | "right" | "top" | "bottom";
/** des supports, kir speaks against, kal is measured, bek is being built, yok is not there yet, mer the middle, ort centred. */
type Box = { id: string; at: Rect; title: ReactNode; text?: string; look?: string; open?: string };
type Link = [from: string, end: End, to: string, end: End, options?: { colour?: string; width?: number; dashed?: boolean; shift?: number; via?: number }];
type SheetFoot = Pick<LooseFoot, "side" | "level" | "name" | "about"> & {
  marks?: string[];
  /** The end of its boxes the line goes to, when it is not the nearest one. */
  end?: End;
  /** Where on its side it stands. */
  along?: number;
};
export type Sheet = {
  w: number;
  h: number;
  boxes: Box[];
  links: Link[];
  /** A line through round times, and other free shapes: colour, width (0 fills) and path. */
  shapes?: [colour: string, width: number, d: string][];
  captions?: [x: number, y: number, text: string, centred?: true][];
  feet: SheetFoot[];
  /** The height at which side feet cross over to a box's top. */
  crossing?: number;
  edges: [string, string, string, string];
  note: string;
};

const nearest: Record<Side, End> = { sol: "left", sag: "right", ust: "top", alt: "bottom" };

export function sheet({ w, h, boxes, links, shapes = [], captions = [], feet: wanted, crossing = 0, edges, note }: Sheet): Drawing {
  const canvas = new Canvas();
  const edge: Rect = [34, 34, w - 68, h - 68];
  chip(canvas, ...edge);
  const rects = new Map(boxes.map((b) => [b.id, b.at]));
  const end = (id: string, which: End, shift = 0): Point => {
    const [x, y, bw, bh] = rects.get(id)!;
    return which === "right" ? [x + bw, y + bh / 2] : which === "left" ? [x, y + bh / 2] : [x + bw / 2 + shift, which === "top" ? y : y + bh];
  };
  const upright = (which: End) => which === "top" || which === "bottom";
  for (const [from, a, to, b, { colour, width, dashed, shift, via } = {}] of links) {
    const p = end(from, a), r = end(to, b, shift);
    let points: Point[];
    if (via !== undefined && upright(a) && upright(b)) points = [p, [p[0], via], [r[0], via], r];
    else if (p[0] === r[0] || p[1] === r[1]) points = [p, r];
    else if (!upright(a) && !upright(b)) points = [p, [(p[0] + r[0]) / 2, p[1]], [(p[0] + r[0]) / 2, r[1]], r];
    else points = upright(a) ? [p, [p[0], r[1]], r] : [p, [r[0], p[1]], r];
    arrow(canvas, points, { colour, width, dashed });
  }
  for (const [colour, width, d] of shapes) {
    if (width) canvas.line(colour, width, d);
    else canvas.fill(colour, d);
  }

  const feet = placed(wanted.map(({ side, level, name, about, marks = [], along }): LooseFoot => ({
    side, level, name, about, marks,
    ...(along !== undefined && (side === "sol" || side === "sag" ? { y: along } : { x: along, y: side === "ust" ? 21 : h - 21 })),
  })), edge);
  feet.forEach((foot, i) => {
    const { side, x, y, level } = foot, beside = side === "sol" || side === "sag", other = wanted[i].end;
    const inX = side === "sol" ? 50 : side === "sag" ? w - 50 : x, inY = side === "ust" ? 50 : side === "alt" ? h - 50 : y;
    const start: Point = beside ? [x + (side === "sol" ? 7 : -7), y] : [x, y + (side === "ust" ? 7 : -7)];
    foot.path = foot.marks.map((id) => {
      const goal = end(id, other ?? nearest[side]), [bx, , bw] = rects.get(id)!;
      if (!beside && x > bx + 8 && x < bx + bw - 8) goal[0] = x;
      return through([start, ...(other && beside ? [[inX, inY], [inX, crossing], [goal[0], crossing], goal] as Point[]
        : beside ? [[inX, inY], [inX, goal[1]], goal] as Point[] : [[inX, inY], [goal[0], inY], goal] as Point[])]);
    }).join("");
    canvas.line(level > 0 ? levelColour[level] : level ? dark : grey, 1.2, foot.path || through([start, [inX, inY]]), level > 0 ? "" : "4 4");
  });

  return {
    w, h, lines: canvas.lines(), feet, edges, note,
    boxes: [
      ...boxes.map(({ id, at: [left, top, width, height], title, text, look, open }) => {
        const shared = { id: "h-" + id, className: "kutu" + (look ? " " + look : ""), style: { left, top, width, height } };
        const inside = <><b>{title}</b>{text && <span>{text}</span>}</>;
        return open ? <button key={id} type="button" data-git={open} {...shared}>{inside}</button> : <div key={id} {...shared}>{inside}</div>;
      }),
      ...captions.map(([left, top, text, centred]) => (
        <span key={`${left}-${top}`} className="baslik" style={{ left, top, ...(centred && { transform: "translateX(-50%)" }) }}>{text}</span>
      )),
    ],
  };
}

/** A timeline: a line across the sheet with a stop under every box. */
export const timeline = (colour: string, y: number, stops: number[]): Sheet["shapes"] => [
  [colour, 2.4, `M62 ${y}H898`],
  [colour, 1.5, stops.map((x) => `M${x} 190V${y}`).join("")],
  [colour, 0, stops.map((x) => square(x - 6, y - 6, 12)).join("")],
];
