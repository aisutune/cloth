// The strategy branch, from the recorder's own records: the newest trade as a timeline, and where the strategy
// stands between its rule and a verdict.
import type { Strategies, TradeView } from "../../../contracts/schemas.ts";
import { coin, percentOf, priceText, sideText, tradeHash } from "../strategies.ts";
import { grey, levelOf, yellow } from "./canvas.ts";
import { capital, clock, longDay, type World } from "./data.ts";
import { sheet, timeline, type Sheet } from "./sheet.tsx";

type Strategy = Strategies["strategies"][number];
export type Newest = { strategy: Strategy; run: string; trade: string; live: boolean };

/** The newest live trade, or else the newest past one. A run that contradicts its own record gives none. */
export function newestTrade(strategies: Strategies): Newest | null {
  const all = strategies.strategies.flatMap((strategy) => strategy.runs.filter((r) => r.status !== "tutarsiz" && !r.replacedBy)
    .flatMap((r) => r.trades.map((t) => ({ strategy, run: r.run, trade: t.tradeId, live: r.kind === "kuru", at: Date.parse(t.at) }))));
  const live = all.filter((t) => t.live);
  return (live.length ? live : all).sort((a, b) => b.at - a.at)[0] ?? null;
}

const stops = [150, 362, 574, 786];

export function strategySheet(world: World, strategies: Strategies, newest: Newest | null, trade: TradeView | null) {
  const strategy = newest?.strategy ?? strategies.strategies.at(0);
  const own = levelOf[world.branches.strateji], ledger = levelOf[world.branches.olcum];
  const recorded = strategy ? 2 : 0;
  const counter = strategy?.runs.find((r) => r.counter)?.counter;
  const failed = strategy?.exam.verdict === "kaldi";
  const step = (id: string, x: number, title: string, text: string, look?: string): Sheet["boxes"][number] => ({
    id, at: [x, 104, 172, 86], title, text, look, ...(newest && { open: tradeHash(newest.run, newest.trade) }),
  });
  const { open, close } = trade ?? {};
  return sheet({
    w: 960, h: 600,
    captions: [
      [66, 62, open ? `1 · Zaman çizgisi: gerçek bir işlem (${coin(open.symbol)}, ${longDay(open.at)}${newest!.live ? "" : ", geçmişten"})` : "1 · Zaman çizgisi: henüz işlem yok"],
      [66, 318, strategy ? `2 · Durum döngüsü: ${strategy.name} şu an nerede?` : "2 · Durum döngüsü: henüz strateji yok"],
      ...(open ? [clock(open.signalCandle), clock(open.at), close ? clock(close.at) : "açık", "sonra"] : [])
        .map((text, i): [number, number, string, true] => [stops[i], 274, text, true]),
    ],
    shapes: timeline(open ? yellow : grey, 256, stops),
    boxes: [
      ...(open ? [
        step("z0", 66, "Sinyal", trade!.snapshot ? "son mum kapandı, fotoğraf çekildi" : "son mum kapandı, fotoğraf yok"),
        step("z1", 276, "Açılış", `${sideText[open.side]}, ${priceText(open.entry)}`),
        close ? step("z2", 488, "Kapanış", `${priceText(close.exit)} · net ${percentOf(close.netPct)}`, close.netPct < 0 ? "kir" : undefined) : step("z2", 488, "Kapanış", "işlem hâlâ açık", "yok"),
        step("z3", 700, "Kayıt", "tek işlemden hüküm çıkmaz", "yok"),
      ] : ["Sinyal", "Açılış", "Kapanış", "Kayıt"].map((title, i) => step("z" + i, [66, 276, 488, 700][i], title, "kayıt yok", "yok"))),
      { id: "c0", at: [66, 372, 160, 76], title: "Tarif", ...(strategy ? { text: "kural kilitli" } : { text: "kayıt yok", look: "yok" }) },
      { id: "c1", at: [276, 372, 160, 76], title: "Sınav", ...(strategy ? { text: failed ? "kaldı" : "geçti", look: failed ? "kir" : "des" } : { text: "kayıt yok", look: "yok" }) },
      { id: "c2", at: [486, 372, 172, 76], title: "Sanal kayıt", text: counter ? `${counter.done} / ${counter.needed} işlem` : "henüz başlamadı, onayını bekliyor", look: "bek" },
      { id: "c3", at: [708, 372, 172, 76], title: "Hüküm", text: "30 işlem dolunca", look: "yok" },
    ],
    links: [
      ["c0", "right", "c1", "left"], ["c1", "right", "c2", "left"], ["c2", "right", "c3", "left", { colour: grey, dashed: true }],
      ["c3", "bottom", "c0", "bottom", { colour: grey, dashed: true, via: 500 }],
    ],
    feet: [
      strategy ? { side: "sol", level: recorded, name: `${capital(strategy.exchange)} mumları`, about: `Motorun okuduğu ${strategy.symbols.length} coinin mumları.`, marks: ["z0"] }
        : { side: "sol", level: recorded, name: "Borsa mumları", about: "Motor henüz bir şey yazmadı.", marks: ["z0"] },
      strategy ? { side: "sol", level: recorded, name: `${strategy.name} kuralı`, about: "Kilitli. Değişirse yeni sürüm ve yeni kayıt gerekir.", marks: ["c0"] }
        : { side: "sol", level: recorded, name: "Strateji kuralı", about: "Motor henüz bir strateji yazmadı.", marks: ["c0"] },
      {
        side: "sag", level: own, name: "CORE'a giden kayıt", marks: ["c3"],
        about: own === 2 ? "Bağlı. CORE cevap verirken bu kayıtları okuyor." : own ? "Kuruluyor. İşlemler ve o anki grafik kaydediliyor, ama CORE cevap verirken onları henüz okumuyor." : "Henüz kayıt yok.",
      },
      {
        side: "alt", level: ledger, name: "Ölçüm defteri", marks: ["c1"], along: 356,
        about: strategy?.exam.card ? "Sınav sonucu orada bir kartta duruyor; işlem sayfası o karta bağlı." : "Sınavın kartı hafızada yok.",
      },
    ],
    edges: ["veri ve kural", "CORE", "", "öbür dallar"],
    note: "Zaman çizgisi bir işlemi, durum döngüsü stratejinin aşamasını gösterir. Hüküm olumsuzsa kesikli yoldan yeni tarife dönülür.",
  });
}
