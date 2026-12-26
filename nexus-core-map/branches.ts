// The memory's branches: their names and what they are for.
export const branches = {
  olcum: { name: "Ölçüm defteri", sign: "" },
  strateji: { name: "Strateji", sign: "M4 18l5-6 4 3 7-9M15 6h5v5" },
  grafik: { name: "Grafik", sign: "M5 4v16M5 7h-2v8h4V7zM12 3v18M12 6h-2v10h4V6zM19 6v14M19 9h-2v7h4V9z" },
  haber: { name: "Haber", sign: "M4 5h13v14H4zM17 9h3v10h-3M7 9h7M7 12.5h7M7 16h4" },
  akis: { name: "Piyasa akışı", sign: "M3 8c3-3 6 3 9 0s6-3 9 0M3 13c3-3 6 3 9 0s6-3 9 0M3 18c3-3 6 3 9 0s6-3 9 0" },
  masan: { name: "Senin masan", sign: "M4 20l1-4L16 5l3 3L8 19zM13.500 7.500l3 3" },
  yeni: { name: "Yeni dal", sign: "M12 5v14M5 12h14" },
} as const;
export type BranchId = keyof typeof branches;
export const isBranch = (id: string): id is BranchId => Object.hasOwn(branches, id);
