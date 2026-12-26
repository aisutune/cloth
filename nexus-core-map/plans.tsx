// The branches that are not open yet, and the way a question will take through CORE. Everything here is a plan:
// the description says so first, and an example says it is one.
import type { BranchId } from "./branches.ts";
import { green, grey, levelOf, orange, white, yellow, type Level } from "./canvas.ts";
import type { World } from "./data.ts";
import { sheet, timeline, type Sheet } from "./sheet.tsx";

export type PlanId = Exclude<BranchId, "olcum" | "strateji"> | "core";
/** Whether a local service answers, and in plain words why not. */
export type Services = Record<"haber" | "toplayici", { answers: boolean; why: string }>;

const supports = { colour: green }, against = { colour: orange }, unknown = { colour: grey, dashed: true };

/** What the news service collects, as of 26 December 2026. It gives the names only with a key that Core does not hold. */
const newsSources = [
  "CoinDesk", "Cointelegraph", "The Block", "Decrypt", "CryptoSlate", "Crypto Briefing", "The Defiant", "Bitcoin Magazine", "Bitcoinsistemi", "Koin Bülteni",
  "Fed basın açıklamaları", "SEC basın açıklamaları", "Kraken durum", "Coinbase durum", "Wu Blockchain (Telegram)", "Whale Alert (Telegram)",
  "Watcher.Guru (Telegram)", "Glassnode (Telegram)", "Cointelegraph (Telegram)", "Bitcoinsistemi (Telegram)", "Binance Duyuruları (Telegram)",
];

const questions = [["Durum ne?", "yükseliş"], ["Büyük resim?", "aynı değil"], ["Seviye?", "tepe 49.960"], ["Hacim?", "kısmen"], ["Akış?", "olağan"], ["Haber?", "sorulacak"]];

const chart = ({ branches }: World): Sheet => ({
  w: 960, h: 680,
  captions: [[66, 62, "1 · Soru yolu: sıra önceden yazılı"], [66, 212, "2 · Kanıt haritası: cevaplar yerine oturur"]],
  boxes: [
    ...questions.map(([title, text], i) => ({ id: "s" + i, at: [66 + i * 139, 94, 132, 68] as [number, number, number, number], title, text, look: i === 5 ? "yok" : undefined })),
    { id: "d0", at: [66, 262, 232, 68], title: "Fiyat EMA 20 üstünde", text: "24 saattir altına inmedi", look: "des" },
    { id: "d1", at: [66, 352, 232, 68], title: "Eğilim güçlü", text: "ADX 34", look: "des" },
    { id: "d2", at: [66, 442, 232, 68], title: "Hacim biraz yüksek", text: "7 günün 1,17 katı", look: "des" },
    { id: "m", at: [376, 340, 208, 92], title: <>BTC 1 saatlikte<br />yükseliyor</>, look: "mer" },
    { id: "o", at: [360, 240, 240, 62], title: "Ölçüm defteri", text: "“Eğilim” sonucu değiştirmiyor", look: "kal" },
    { id: "k0", at: [662, 262, 232, 68], title: "Büyük resim zayıf", text: "4 saatlik EMA 200 altında", look: "kir" },
    { id: "k1", at: [662, 352, 232, 68], title: "Gün tepesi yakın", text: "%1,6 yukarıda", look: "kir" },
    { id: "k2", at: [662, 442, 232, 68], title: "Son mum isteksiz", text: "hacmi 0,45 kat", look: "kir" },
    { id: "b0", at: [66, 534, 232, 68], title: "Haber: bilinmiyor", text: "Haber dalına sorulacak", look: "yok" },
    { id: "b1", at: [662, 534, 232, 68], title: "Likidasyon: bilinmiyor", text: "Akış dalından istenecek", look: "yok" },
  ],
  links: [
    ...[0, 1, 2, 3, 4].map((i): Sheet["links"][number] => ["s" + i, "right", "s" + (i + 1), "left"]),
    ["d0", "right", "m", "left", supports], ["d1", "right", "m", "left", supports], ["d2", "right", "m", "left", supports],
    ["k0", "left", "m", "right", against], ["k1", "left", "m", "right", against], ["k2", "left", "m", "right", against],
    ["o", "bottom", "m", "top", { colour: white, width: 3 }],
    ["b0", "right", "m", "bottom", { ...unknown, shift: -60 }], ["b1", "left", "m", "bottom", { ...unknown, shift: 60 }],
  ],
  feet: [
    { side: "sol", level: 0, name: "Mumlar", about: "Dal açılınca fiyat ve eğilim buradan gelecek.", marks: ["d0", "d1"] },
    { side: "sol", level: 0, name: "Hacim", about: "Dal açılınca hacim buradan gelecek.", marks: ["d2"] },
    { side: "ust", level: 0, name: "Soru sırası", about: "Sıra önceden yazılı; Hacı değiştiremez.", marks: ["s0"], along: 132 },
    { side: "sag", level: levelOf[branches.grafik], name: "CORE'a giden okuma", about: "Ortadaki okuma, karşı çıkanlar ve bilinmeyenler gider." },
    { side: "alt", level: levelOf[branches.haber], name: "Haber dalı", about: "“Haber var mı?” sorusu buradan gider.", marks: ["b0"], along: 182 },
    { side: "alt", level: levelOf[branches.akis], name: "Piyasa akışı dalı", about: "Likidasyon sayısı buradan istenir.", marks: ["b1"], along: 778 },
  ],
  edges: ["veri", "CORE", "sıra", "öbür dallar"],
  note: "Plan. Yeşil destekler, turuncu karşı çıkar, kalın beyaz ölçülmüş bağdır, kesikli hat bilinmeyendir. Sayılar 25 Aralık'taki gerçek örnekten; dal henüz açılmadığı için ayakları sönük.",
});

const news = ({ branches }: World, { haber }: Services): Sheet => ({
  w: 960, h: 640, crossing: 96,
  captions: [[66, 62, "Zaman çizgisi: hangisi önce oldu? (örnek)"]],
  shapes: timeline(yellow, 256, [162, 382, 602, 802]),
  boxes: [
    { id: "a", at: [72, 112, 180, 78], title: "Fiyat kıpırdadı", text: "örnek, 14:01", look: "kir" },
    { id: "b", at: [292, 112, 180, 78], title: "Haber düştü", text: "örnek, 14:04" },
    { id: "c", at: [512, 112, 180, 78], title: "Hacim arttı", text: "örnek, 14:05" },
    { id: "d", at: [712, 112, 180, 78], title: "İkinci kaynak", text: "örnek, 14:20" },
    { id: "m", at: [346, 386, 276, 96], title: "İlk kıpırtının sebebi bu haber değil", text: "fiyat ondan önce oynadı", look: "mer" },
  ],
  links: [["a", "bottom", "m", "left", against], ["b", "bottom", "m", "top", { colour: yellow, via: 330 }]],
  feet: [
    ...newsSources.map((name): Sheet["feet"][number] => ({
      side: "sol", level: haber.answers ? 1 : 0, name, marks: ["b"], end: "top",
      about: haber.answers ? "Haber motoru bunu topluyor. Dal açılınca hat bağlanacak." : haber.why,
    })),
    { side: "ust", level: 0, name: "Sıra kuralı", about: "Fiyat haberden önce oynadıysa haber sebep sayılmaz.", marks: ["a"], along: 162 },
    { side: "sag", level: levelOf[branches.haber], name: "CORE'a giden sonuç", about: "Dal sınavını geçince açılacak.", marks: ["m"] },
    { side: "alt", level: levelOf[branches.grafik], name: "Grafik dalı", about: "Fiyatın ne zaman oynadığı buradan sorulur.", marks: ["m"], along: 484 },
  ],
  edges: ["21 haber kaynağı", "CORE", "kural", "öbür dallar"],
  note: "Plan. Soldaki her ayak gerçek bir haber kaynağı: 14 site, 7 Telegram kanalı. Liste 26 Aralık 2026'dan; haber servisi adları anahtarsız vermiyor. Ortadaki olaylar örnek.",
});

const desk = ({ branches }: World): Sheet => ({
  w: 960, h: 420,
  captions: [[66, 62, "Zaman çizgisi: kararların"], [186, 290, "24 Aralık", true], [480, 290, "25 Aralık", true], [774, 290, "26 Aralık", true]],
  shapes: timeline(grey, 272, [186, 480, 774]),
  boxes: [
    { id: "a", at: [80, 104, 212, 86], title: "Nexus UI V1.0", text: "yayınlandı" },
    { id: "b", at: [374, 104, 212, 86], title: "Dört diyagram türü", text: "her dal kendine uyanı seçer" },
    { id: "c", at: [668, 104, 212, 86], title: "Önce çizim", text: "anlaşmadan sistem değişmez" },
  ],
  links: [],
  feet: [
    { side: "sol", level: levelOf[branches.masan], name: "Sen", about: "Buraya yalnız sen yazarsın.", marks: ["a"] },
    { side: "sag", level: levelOf[branches.masan], name: "CORE'a giden kararlar", about: "CORE okur, değiştiremez.", marks: ["c"] },
  ],
  edges: ["sen", "CORE", "", ""],
  note: "Plan. Kararların sırayla durur. CORE okur ama değiştiremez.",
});

const flow = ({ branches }: World, { toplayici }: Services): Sheet => ({
  w: 960, h: 460,
  boxes: [
    { id: "a", at: [110, 90, 220, 70], title: "Likidasyon", text: "sayı" },
    { id: "b", at: [110, 196, 220, 70], title: "Fonlama", text: "sayı" },
    { id: "c", at: [110, 302, 220, 70], title: "Açık pozisyon", text: "sayı" },
    { id: "m", at: [400, 186, 160, 90], title: "Sayı paketi", text: "yorum yok", look: "mer" },
    { id: "g", at: [640, 90, 200, 70], title: "Grafik", text: "ister" },
    { id: "h", at: [640, 196, 200, 70], title: "Haber", text: "ister" },
    { id: "k", at: [640, 302, 200, 70], title: "CORE", text: "ister" },
  ],
  links: [["a", "right", "m", "left"], ["b", "right", "m", "left"], ["c", "right", "m", "left"], ["m", "right", "g", "left"], ["m", "right", "h", "left"], ["m", "right", "k", "left"]],
  feet: [
    { side: "sol", level: toplayici.answers ? 1 : 0, name: "Likidasyon toplayıcı", about: toplayici.answers ? "Toplayıcı çalışıyor. Dal açılınca hat bağlanacak." : toplayici.why, marks: ["a"], along: 125 },
    { side: "sol", level: 0, name: "Fonlama", about: "Borsadan okunacak.", marks: ["b"], along: 231 },
    { side: "sol", level: 0, name: "Açık pozisyon", about: "Borsadan okunacak.", marks: ["c"], along: 337 },
    { side: "sag", level: levelOf[branches.grafik], name: "Grafik dalı", about: "İsteyince sayı alır.", marks: ["g"], along: 125 },
    { side: "sag", level: levelOf[branches.haber], name: "Haber dalı", about: "İsteyince sayı alır.", marks: ["h"], along: 231 },
    { side: "sag", level: levelOf[branches.akis], name: "CORE", about: "İsteyince sayı alır.", marks: ["k"], along: 337 },
  ],
  edges: ["sayı kaynakları", "isteyenler", "", ""],
  note: "Plan. Burada yapay zeka yok. Yalnız sayı verir, isteyen dal alır.",
});

const fresh = (): Sheet => ({
  w: 960, h: 400,
  boxes: [0, 1, 2, 3, 4, 5].map((i) => ({ id: "y" + i, at: [90 + (i % 3) * 280, 100 + Math.floor(i / 3) * 116, 220, 84], title: "boş yer", look: "yok" })),
  links: [],
  feet: [
    { side: "sol", level: -1, name: "Boş ayak", about: "Yeni dalın kaynağı buraya takılır." },
    { side: "sag", level: -1, name: "Boş ayak", about: "CORE hattı buraya takılır." },
  ],
  edges: ["kaynak", "CORE", "", ""],
  note: "Plan. Yeni bir dal eklenince önce boş zemini gelir. CORE'a dokunulmaz, yalnız bir hat çekilir.",
});

function inside({ branches }: World): Sheet {
  const look = (level: Level) => (level === 2 ? "des" : level === 1 ? "bek" : "yok");
  const chartLevel = levelOf[branches.grafik], newsLevel = levelOf[branches.haber], ledger = levelOf[branches.olcum], strategy = levelOf[branches.strateji];
  const answered = Object.values(branches).includes("bagli");
  const words = (level: Level, building: string) => (level === 2 ? "bağlı" : level === 1 ? building : "henüz kapalı");
  return {
    w: 960, h: 520,
    captions: [[66, 62, "Soru yolu: bir soru CORE'da nasıl dolaşır?"]],
    boxes: [
      { id: "a", at: [80, 200, 150, 84], title: "Soru", text: "senden gelir" },
      { id: "b", at: [286, 200, 160, 84], title: "Kim bilir?", text: "henüz yazılmadı", look: "bek ort" },
      { id: "g", at: [506, 96, 160, 66], title: "Grafik", text: words(chartLevel, "kuruluyor"), look: look(chartLevel) },
      { id: "h", at: [506, 184, 160, 66], title: "Haber", text: words(newsLevel, "kuruluyor"), look: look(newsLevel) },
      { id: "o", at: [506, 272, 160, 66], title: "Ölçüm defteri", text: words(ledger, "kartlar hazır, yol yok"), look: look(ledger) },
      { id: "s", at: [506, 360, 160, 66], title: "Strateji", text: words(strategy, "kuruluyor"), look: look(strategy) },
      { id: "c", at: [724, 200, 160, 84], title: "Birleştir", text: "henüz yazılmadı", look: "yok ort" },
    ],
    links: [
      ["a", "right", "b", "left", { colour: yellow, dashed: true }],
      ...(["g", "h", "o", "s"] as const).map((id): Sheet["links"][number] => ["b", "right", id, "left", unknown]),
      ...(["g", "h", "o", "s"] as const).map((id): Sheet["links"][number] => [id, "right", "c", "left", unknown]),
      ["c", "bottom", "a", "bottom", { ...unknown, via: 456 }],
    ],
    feet: [
      { side: "sol", level: answered ? 2 : 1, name: "Sorun", about: answered ? "Sorun, cevabı bilen dallara gidiyor." : "Kapısı açık, ama bugün hazır bir deneme cevabı dönüyor.", marks: ["a"] },
      { side: "sag", level: 0, name: "Cevap", about: "Gerçek cevap yolu son adımda kurulacak.", marks: ["c"] },
      { side: "ust", level: 0, name: "Yönlendirme tablosu", about: "Henüz yazılmadı. Hangi soruyu hangi dalın bildiğini yazacak.", marks: ["b"], along: 414 },
    ],
    edges: ["soru", "cevap", "kural", ""],
    note: "Plan. Bu yol henüz çalışmıyor. CORE soruyu cevabı bilen dallara gönderecek, sonra birleştirecek. Alttaki dönüş: sonra ne olduğu sayılacak, yol böyle öğrenilecek.",
  };
}

export function plan(id: PlanId, world: World, services: Services) {
  const made: Record<PlanId, () => Sheet> = {
    grafik: () => chart(world), haber: () => news(world, services), masan: () => desk(world), akis: () => flow(world, services), yeni: fresh, core: () => inside(world),
  };
  return sheet(made[id]());
}
