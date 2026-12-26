// Moves the drawing under its window: dragging, arrow keys, Ctrl and the wheel. It writes one transform per frame
// and never draws the boxes again, so moving costs the same however many cards there are.
import type { Drawing } from "./canvas.ts";

export class Camera {
  private x = 0;
  private y = 0;
  private scale = 1;
  private width = 0;
  private height = 0;
  private frame = 0;
  private grip: { x: number; y: number; fromX: number; fromY: number } | null = null;
  private moved = false;
  /** Whether the reader has moved or zoomed it since it stood in the middle. */
  private steered = false;
  private stops: (() => void)[] = [];

  constructor(private readonly view: HTMLElement, private readonly ground: HTMLElement, private readonly drawing: Drawing) {
    this.on(view, "pointerdown", (e) => {
      this.moved = false;
      view.classList.remove("klavye");
      if (e.button === 0) this.grip = { x: e.clientX, y: e.clientY, fromX: this.x, fromY: this.y };
    });
    this.on(window, "pointermove", (e) => {
      if (!this.grip) return;
      const dx = e.clientX - this.grip.x, dy = e.clientY - this.grip.y;
      if (!this.moved) {
        if (Math.hypot(dx, dy) < 6) return;
        this.moved = this.steered = true;
        view.classList.add("tut");
      }
      this.x = this.grip.fromX + dx;
      this.y = this.grip.fromY + dy;
      this.ask();
    }, { passive: true });
    const release = () => {
      if (!this.grip) return;
      this.grip = null;
      view.classList.remove("tut");
      if (this.moved) setTimeout(() => { this.moved = false; });
    };
    this.on(window, "pointerup", release);
    this.on(window, "pointercancel", release);
    // The click that ends a drag opens nothing.
    this.on(view, "click", (e) => { if (this.moved) e.stopPropagation(); }, { capture: true });
    this.on(view, "wheel", (e) => {
      if (!e.ctrlKey && !e.metaKey) return;
      e.preventDefault();
      const box = view.getBoundingClientRect();
      this.zoom(e.deltaY < 0 ? 1.12 : 0.89, e.clientX - box.left, e.clientY - box.top);
    }, { passive: false });
    this.on(view, "keyup", (e) => { if (e.key === "Tab" && e.target === view) view.classList.add("klavye"); });
    this.on(view, "keydown", (e) => {
      if (e.target !== view) return;
      const step = { ArrowLeft: [60, 0], ArrowRight: [-60, 0], ArrowUp: [0, 60], ArrowDown: [0, -60] }[e.key];
      if (step) {
        e.preventDefault();
        this.steered = true;
        this.x += step[0];
        this.y += step[1];
        this.ask();
      } else if (e.key === "+") this.zoom(1.2);
      else if (e.key === "-") this.zoom(0.83);
    });
    // A box the keyboard reaches outside the window is brought into it.
    this.on(view, "focusin", (e) => {
      const box = e.target as HTMLElement;
      if (box === view || !box.matches(":focus-visible")) return;
      const at = box.getBoundingClientRect(), window = view.getBoundingClientRect(), edge = 16;
      this.x += Math.max(0, window.left + edge - at.left) + Math.min(0, window.right - edge - at.right);
      this.y += Math.max(0, window.top + edge - at.top) + Math.min(0, window.bottom - edge - at.bottom);
      this.place();
    });
    this.on(window, "resize", () => {
      if (drawing.whole && !this.steered) return this.centre();
      if (view.clientWidth === this.width) return;
      this.width = view.clientWidth;
      this.ask();
    });
    this.centre();
  }

  stop() {
    cancelAnimationFrame(this.frame);
    for (const stop of this.stops) stop();
  }

  centre() {
    const { w, h, scale, least = 0.74, whole } = this.drawing;
    this.width = this.view.clientWidth;
    this.steered = false;
    // What a pressed foot says stands right below the window and stays in sight.
    const top = this.view.getBoundingClientRect().top + window.scrollY;
    const tallest = whole ? Math.max(700, window.innerHeight - top - 56) : 700;
    this.scale = scale ?? Math.max(least, Math.min(1.1, this.width / w, whole ? (tallest - 30) / h : 1.1));
    this.height = Math.round(Math.max(340, Math.min(tallest, h * this.scale + 30)));
    this.view.style.height = this.height + "px";
    this.x = scale && w * scale > this.width ? 0 : (this.width - w * this.scale) / 2;
    this.y = scale ? 0 : (this.height - h * this.scale) / 2;
    this.place();
  }

  zoom(by: number, x = this.width / 2, y = this.height / 2) {
    this.steered = true;
    const next = Math.min(1.7, Math.max(0.7, this.scale * by));
    this.x = x - (x - this.x) * next / this.scale;
    this.y = y - (y - this.y) * next / this.scale;
    this.scale = next;
    this.ask();
  }

  private on<K extends keyof HTMLElementEventMap>(target: HTMLElement | Window, type: K, listener: (event: HTMLElementEventMap[K]) => void, options?: AddEventListenerOptions) {
    target.addEventListener(type, listener as EventListener, options);
    this.stops.push(() => target.removeEventListener(type, listener as EventListener, options));
  }
  private ask() {
    this.frame ||= requestAnimationFrame(() => this.place());
  }
  /** A drawing smaller than its window stands in the middle; a larger one never leaves more than a small edge empty. */
  private place() {
    this.frame = 0;
    const fit = (at: number, size: number, room: number) => (size <= room ? (room - size) / 2 : Math.min(24, Math.max(room - size - 24, at)));
    this.x = fit(this.x, this.drawing.w * this.scale, this.width);
    this.y = fit(this.y, this.drawing.h * this.scale, this.height);
    this.ground.style.transform = `translate(${this.x.toFixed(1)}px,${this.y.toFixed(1)}px) scale(${this.scale})`;
  }
}
