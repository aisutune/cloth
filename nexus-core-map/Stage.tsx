// Shows one drawing in its window, with its feet and the words below. Pressing a foot, or searching, marks the boxes
// in place, so four hundred of them are not drawn again.
import { useEffect, useLayoutEffect, useRef, useState, type RefObject } from "react";
import { Camera } from "./camera.ts";
import { levelColour, verdicts, type Drawing, type Level } from "./canvas.ts";
import { verdictWord } from "./data.ts";
import { Mark } from "./parts.tsx";

const levelWords: [Level, string][] = [[2, "bağlı"], [1, "kuruluyor"], [0, "bağlı değil ya da eski"], [-1, "boş ayak"]];
const sides = ["Sol", "Sağ", "Üst", "Alt"];

type Props = {
  drawing: Drawing;
  /** Said while no foot is pressed. */
  hint: string;
  camera: RefObject<Camera | null>;
  /** The boxes a search found, by their address. */
  lit: ReadonlySet<string>;
  /** The foot a search asked for; a new object asks again. */
  wanted: { foot: string } | null;
};

export function Stage({ drawing, hint, camera, lit, wanted }: Props) {
  const view = useRef<HTMLDivElement>(null), ground = useRef<HTMLDivElement>(null);
  const [pressed, setPressed] = useState(-1);
  const shown = pressed < 0 ? undefined : drawing.feet[pressed];

  useLayoutEffect(() => {
    const own = camera.current = new Camera(view.current!, ground.current!, drawing);
    return () => {
      own.stop();
      if (camera.current === own) camera.current = null;
    };
  }, [drawing, camera]);
  useEffect(() => {
    if (wanted) setPressed(drawing.feet.findIndex((f) => f.name === wanted.foot));
  }, [drawing, wanted]);
  useEffect(() => {
    const marks = new Set(shown?.marks.map((id) => "h-" + id));
    for (const box of ground.current!.querySelectorAll("[id^='h-']")) box.classList.toggle("vur", marks.has(box.id));
    ground.current!.classList.toggle("sus", marks.size > 0);
  }, [drawing, shown]);
  useEffect(() => {
    let any = false;
    for (const box of ground.current!.querySelectorAll<HTMLElement>("[data-in]")) {
      const found = lit.has(box.dataset.in!);
      box.classList.toggle("bl", found);
      any ||= found;
    }
    ground.current!.classList.toggle("ariyor", any);
  }, [drawing, lit]);

  return (
    <>
      <div className="cer" ref={view} tabIndex={0} role="group" aria-label="Çizim. Sürükleyerek ya da ok tuşlarıyla gez.">
        <div className="dun" ref={ground} style={{ width: drawing.w, height: drawing.h }}>
          <svg width={drawing.w} height={drawing.h} aria-hidden="true">
            {drawing.lines.map(({ colour, width, dash, d }) => width
              ? <path key={colour + width + dash} d={d} fill="none" stroke={colour} strokeWidth={width} strokeDasharray={dash || undefined} />
              : <path key={colour} d={d} fill={colour} />)}
            <path id="vurgu" fill="none" stroke="#fff" strokeWidth="3" d={shown?.path ?? ""} />
          </svg>
          {drawing.boxes}
          {drawing.feet.map((f, i) => (
            <button key={i} type="button" className={"ay d" + f.level} data-ay={i} aria-pressed={i === pressed} aria-label={f.name} title={f.name}
              style={{ "--c": levelColour[f.level], left: f.x, top: f.y }} onClick={() => setPressed(i === pressed ? -1 : i)} />
          ))}
        </div>
      </div>
      <div className="alt-s">
        <p id="bilgi" aria-live="polite">
          {shown ? <><b>{shown.name}</b><br />{shown.about}{shown.go && <> <button type="button" data-in={shown.go}>O konuya geç</button></>}</> : hint}
        </p>
        {drawing.edges && <p className="az">{drawing.edges.flatMap((text, i) => (text ? [{ side: sides[i], text }] : [])).map(({ side, text }, i) => <span key={side}>{i > 0 && " · "}<b>{side}:</b> {text}</span>)}</p>}
        <p>{drawing.note}</p>
        <div className="lejant">
          {drawing.legend && verdicts.map((v) => <span key={v} className="hu"><Mark verdict={v} />{verdictWord[v]}</span>)}
          {levelWords.map(([level, text]) => <span key={level} className="ay-l"><i className={"ay d" + level} style={{ "--c": levelColour[level] }} />{text}</span>)}
        </div>
      </div>
    </>
  );
}
