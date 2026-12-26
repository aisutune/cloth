// The search field and what it finds. "/" goes to it, the arrows choose, Enter opens, Esc clears.
import { useEffect, useMemo, useRef, useState } from "react";
import type { World } from "./data.ts";
import { Mark } from "./parts.tsx";
import { indexOf, kinds, search, type Entry, type Kind } from "./search.ts";

type Props = { world: World; onFound: (found: [Kind, Entry[]][]) => void; onOpen: (entry: Entry) => void };

export function SearchBox({ world, onFound, onOpen }: Props) {
  const index = useMemo(() => indexOf(world), [world]);
  const [asked, setAsked] = useState("");
  const [open, setOpen] = useState(false);
  const [chosen, setChosen] = useState(-1);
  const field = useRef<HTMLInputElement>(null), frame = useRef<HTMLDivElement>(null);
  const found = useMemo(() => search(index, asked), [index, asked]);
  const listed = useMemo(() => (found ?? []).map(([kind, list]) => ({ kind, total: list.length, entries: list.slice(0, kinds[kind]) })), [found]);
  const entries = listed.flatMap((g) => g.entries);

  useEffect(() => onFound(found ?? []), [found, onFound]);
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== "/" || e.ctrlKey || e.metaKey || e.altKey || (e.target as HTMLElement).matches("input, textarea, select")) return;
      e.preventDefault();
      field.current?.focus();
    };
    const onPress = (e: PointerEvent) => { if (!frame.current?.contains(e.target as Node)) setOpen(false); };
    document.addEventListener("keydown", onKey);
    document.addEventListener("pointerdown", onPress);
    return () => {
      document.removeEventListener("keydown", onKey);
      document.removeEventListener("pointerdown", onPress);
    };
  }, []);

  const ask = (text: string) => {
    setAsked(text);
    setChosen(-1);
    setOpen(true);
  };
  const choose = (step: number) => {
    if (!entries.length) return;
    const next = (chosen + step + entries.length) % entries.length;
    setChosen(next);
    frame.current?.querySelector(`[data-sn="${next}"]`)?.scrollIntoView({ block: "nearest" });
  };

  return (
    <div className="arama" ref={frame}>
      <input id="ara" ref={field} type="search" placeholder="Ara" aria-label="Hafızada ara" autoComplete="off" spellCheck={false} maxLength={100}
        value={asked} onChange={(e) => ask(e.target.value)} onFocus={() => setOpen(true)}
        onKeyDown={(e) => {
          if (e.key === "ArrowDown" || e.key === "ArrowUp") {
            e.preventDefault();
            choose(e.key === "ArrowDown" ? 1 : chosen < 0 ? 0 : -1);
          } else if (e.key === "Enter" && entries.length) onOpen(entries[Math.max(0, chosen)]);
          else if (e.key === "Escape") {
            e.preventDefault();
            ask("");
            field.current?.blur();
          }
        }} />
      <div id="sonuc" hidden={!found || !open}>
        {found && !listed.length && <p>Hafızada böyle bir şey yok.</p>}
        {listed.map(({ kind, total, entries: some }) => (
          <section key={kind} aria-label={kind}>
            <h4>{kind}<em>{total}</em></h4>
            {some.map((entry) => {
              const at = entries.indexOf(entry);
              return (
                <button key={at} type="button" className={`sn${entry.old ? " es" : ""}${at === chosen ? " on" : ""}`} data-sn={at} onClick={() => onOpen(entry)}>
                  {entry.verdict && <Mark verdict={entry.verdict} />}<span>{entry.title}<small>{entry.about}</small></span>
                </button>
              );
            })}
            {total > some.length && <p>{total - some.length} tane daha var; bir sözcük daha yaz.</p>}
          </section>
        ))}
      </div>
    </div>
  );
}
