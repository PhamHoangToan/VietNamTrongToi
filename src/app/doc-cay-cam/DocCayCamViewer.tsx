"use client";
import dynamic from "next/dynamic";
import { useState } from "react";

const DocCayCamScene = dynamic(() => import("./DocCayCamScene"), {
  ssr: false,
  loading: () => <div role="status" className="grid h-full place-items-center text-sm text-vn-deep">Đang tải mô hình…</div>,
});

type Vec = [number, number, number];
export type Mode = "nay" | "1947" | "1954";
export type View = { id: string; label: string; position: Vec; target: Vec; fov: number };

// Toạ độ three.js (mét): camera Blender (x, y, z) -> (x, z, -y). Góc đầu của mỗi chế độ là góc mặc định.
const MODES: { id: Mode; label: string; caption: string; views: View[] }[] = [
  {
    id: "nay",
    label: "Hiện trạng",
    caption: "Khu di tích bên quốc lộ 55, dựng theo ảnh. Nhà dân xung quanh chỉ là khối gợi bối cảnh.",
    views: [
      { id: "toan-canh", label: "Toàn cảnh", position: [88, 78, 150], target: [0, -4, 16], fov: 22 },
      { id: "doc", label: "Con dốc", position: [0, 14, 215], target: [0, -4, 30], fov: 16 },
      { id: "cong", label: "Cổng di tích", position: [13, 6, 35.5], target: [-0.5, 3.8, 18], fov: 40 },
      { id: "nha-bia", label: "Nhà bia", position: [4.5, 3.4, 11.5], target: [0, 3, 0], fov: 33 },
      { id: "tren-cao", label: "Trên cao", position: [0, 170, 62], target: [0, 0, 16], fov: 21 },
    ],
  },
  {
    id: "1947",
    label: "Tháng 3/1947",
    caption:
      "PHỤC DỰNG MINH HỌA THEO TƯ LIỆU LỊCH SỬ – KHÔNG PHẢI SƠ ĐỒ TÁC CHIẾN NGUYÊN BẢN. Xe, người, cây cỏ, mặt đường là minh họa; địa hình mượn địa hình hiện nay.",
    views: [{ id: "sa-ban-1947", label: "Sa bàn 1947", position: [-28, 64, 150], target: [-2, -5, 32], fov: 22 }],
  },
  {
    id: "1954",
    label: "Tập kết 1954",
    caption: "Không gian thuyết minh do triển lãm biên soạn theo bia tại di tích; không tái hiện bến, tàu hay đoàn người.",
    views: [{ id: "bang-1954", label: "Bảng 1954", position: [95, -1, 49], target: [95, -7, 14], fov: 24 }],
  },
];

const PARTS: Record<Mode, { label: string; nodes: string[] }[]> = {
  nay: [
    { label: "Địa hình", nodes: ["DIA_HINH", "DE_TRUNG_BAY"] },
    { label: "Cảnh quan", nodes: ["CAY_2025", "NHA_DAN", "CAY_TRONG_SAN"] },
    { label: "Khu tưởng niệm", nodes: ["KHU_TUONG_NIEM"] },
  ],
  "1947": [
    { label: "Địa hình", nodes: ["DIA_HINH", "DE_TRUNG_BAY"] },
    { label: "Cảnh quan", nodes: ["CAY_1947"] },
  ],
  "1954": [],
};

const button = "rounded border border-vn-cream/40 px-3 py-1.5 text-sm hover:bg-vn-cream/10 aria-pressed:border-vn-gold aria-pressed:text-vn-gold";

export default function DocCayCamViewer() {
  // request đổi mỗi lần bấm, để bấm lại góc đang chọn vẫn đưa camera về chỗ cũ
  const [{ mode, view, request }, setView] = useState({ mode: MODES[0], view: MODES[0].views[0], request: 0 });
  const [hidden, setHidden] = useState<string[]>([]);

  return (
    <section className="mt-6 space-y-3">
      <div role="group" aria-label="Thời kỳ" className="flex flex-wrap gap-2">
        {MODES.map((m) => (
          <button key={m.id} type="button" aria-pressed={m.id === mode.id} onClick={() => setView({ mode: m, view: m.views[0], request: request + 1 })} className={button}>
            {m.label}
          </button>
        ))}
      </div>
      <div role="group" aria-label="Góc nhìn" className="flex flex-wrap gap-2">
        {mode.views.map((v) => (
          <button key={v.id} type="button" aria-pressed={v.id === view.id} onClick={() => setView({ mode, view: v, request: request + 1 })} className={button}>
            {v.label}
          </button>
        ))}
      </div>
      <div className="flex flex-wrap gap-4 text-sm">
        {PARTS[mode.id].map((p) => (
          <label key={p.label} className="flex items-center gap-2">
            <input
              type="checkbox"
              checked={!hidden.includes(p.nodes[0])}
              onChange={(e) => setHidden(e.target.checked ? hidden.filter((n) => !p.nodes.includes(n)) : [...hidden, ...p.nodes])}
            />{" "}
            {p.label}
          </label>
        ))}
      </div>
      <p aria-live="polite" className="rounded border border-vn-gold/50 px-3 py-2 text-sm">{mode.caption}</p>
      <div role="img" aria-label={`Mô hình 3D: Di tích Dốc Cây Cám, ${view.label.toLowerCase()}`} className="relative h-[65vh] w-full overflow-hidden rounded bg-[#b4bcc2]">
        <DocCayCamScene view={view} request={request} mode={mode.id} hidden={hidden} />
      </div>
      <p className="text-xs text-vn-cream/60">
        Kéo để xoay, cuộn hoặc chụm hai ngón để phóng to, chuột phải hoặc hai ngón để di chuyển. Lần đầu tải khoảng 5 MB.
      </p>
    </section>
  );
}
