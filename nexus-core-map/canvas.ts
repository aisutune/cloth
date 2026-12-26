// Lines and measures shared by every drawing of the memory map. The drawing itself is approved and locked
// (vault note 12), so numbers here and in the files beside it are its own: change none of them alone.
import type { ReactNode } from "react";
import type { MemoryMap } from "../../../contracts/schemas.ts";

export const green = "#3dff7c", yellow = "#ffe03a", orange = "#ff8a5c", grey = "#7c8680", dark = "#39403c", white = "#f1f5f2";
export const verdicts = ["tuttu", "belirsiz", "tutmadi", "betimleyici"] as const;
export type Verdict = (typeof verdicts)[number];
export const verdictColour: Record<Verdict, string> = { tuttu: green, belirsiz: yellow, tutmadi: "#939d97", betimleyici: white };

/** 2 connected, 1 being built, 0 unconnected or old, -1 a free place. */
export type Level = 2 | 1 | 0 | -1;
export const levelColour: Record<Level, string> = { 2: green, 1: yellow, 0: grey, [-1]: dark };
export type BranchState = MemoryMap["branches"][number]["state"];
export const levelOf: Record<BranchState, Level> = { bagli: 2, kuruluyor: 1, "bagli-degil": 0 };

export type Point = [number, number];
export type Rect = [x: number, y: number, width: number, height: number];
export type Side = "sol" | "sag" | "ust" | "alt";

/** A square on a drawing's edge: something the drawing is, or could be, connected to. */
export type Foot = {
  side: Side;
  level: Level;
  name: string;
  about: string;
  /** Boxes that belong to it, by the end of their id. */
  marks: string[];
  /** The line that lights up when it is pressed. */
  path: string;
  /** The topic it can open. */
  go?: string;
  x: number;
  y: number;
};
/** A foot before it has its place: whatever is missing is worked out from its side. */
export type LooseFoot = Omit<Foot, "x" | "y" | "path"> & { x?: number; y?: number; path?: string };

export type Line = { colour: string; width: number; dash: string; d: string };
export type Drawing = {
  w: number;
  h: number;
  lines: Line[];
  boxes: ReactNode;
  feet: Foot[];
  /** What the feet of each side are: left, right, top, bottom. */
  edges?: [string, string, string, string];
  note: string;
  /** Whether the cards' colours are explained below. */
  legend?: true;
  /** The smallest scale that still fits it, and a scale it always opens at. */
  least?: number;
  scale?: number;
  /** Opens with all of it in sight; its window grows with the browser's. */
  whole?: true;
};

/** Collects lines so that all of one colour and width become a single element. */
export class Canvas {
  private groups = new Map<string, Line & { parts: string[] }>();
  private add(colour: string, width: number, dash: string, d: string) {
    const key = `${colour}|${width}|${dash}`;
    if (!this.groups.has(key)) this.groups.set(key, { colour, width, dash, d: "", parts: [] });
    this.groups.get(key)!.parts.push(d);
  }
  line(colour: string, width: number, d: string, dash = "") {
    this.add(colour, width, dash, d);
  }
  fill(colour: string, d: string) {
    this.add(colour, 0, "", d);
  }
  lines(): Line[] {
    return [...this.groups.values()].map(({ colour, width, dash, parts }) => ({ colour, width, dash, d: parts.join("") }));
  }
}

export const square = (x: number, y: number, w: number, h = w) => `M${x} ${y}h${w}v${h}h${-w}z`;
export const through = (points: Point[]) => points.map(([x, y], i) => `${i ? "L" : "M"}${x} ${y}`).join("");

/** A line through the points, with an arrow head at its end. */
export function arrow(canvas: Canvas, points: Point[], { colour = grey, width = 1.5, dashed = false, head = true } = {}) {
  const [a, b] = points.slice(-2);
  const length = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
  const x = (b[0] - a[0]) / length, y = (b[1] - a[1]) / length;
  canvas.line(colour, width, through(points), dashed ? "5 6" : "");
  if (head) canvas.fill(colour, `M${b[0]} ${b[1]}l${-9 * x - 4.5 * y} ${-9 * y + 4.5 * x}l${9 * y} ${-9 * x}z`);
}

/** The double edge of a chip. */
export function chip(canvas: Canvas, x: number, y: number, w: number, h: number) {
  canvas.line(grey, 1.2, square(x, y, w, h) + square(x + 7, y + 7, w - 14, h - 14));
}

/** Gives every foot its place. One without its own is spread evenly along its side. */
export function placed(feet: LooseFoot[], [x, y, w, h]: Rect): Foot[] {
  for (const side of ["sol", "sag", "ust", "alt"] as const) {
    const list = feet.filter((f) => f.side === side && f.x === undefined);
    const upright = side === "sol" || side === "sag";
    const room = (upright ? h : w) - 40;
    list.forEach((f, i) => {
      const at = (upright ? y : x) + 20 + room * (i + 0.5) / list.length;
      if (upright) {
        f.x = side === "sol" ? x - 13 : x + w + 13;
        f.y ??= at;
      } else {
        f.x = at;
        f.y = side === "ust" ? y - 13 : y + h + 13;
      }
    });
  }
  return feet.map((f) => ({ path: "", ...f, x: f.x!, y: f.y! }));
}
