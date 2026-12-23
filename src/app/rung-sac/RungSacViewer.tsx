"use client";
import dynamic from "next/dynamic";
import { useState } from "react";

const RungSacScene = dynamic(() => import("./RungSacScene"), {
  ssr: false,
  loading: () => <div role="status" className="grid h-full place-items-center text-sm text-vn-deep">Đang tải mô hình…</div>,
});

type Vec = [number, number, number];
export type View = { id: string; label: string; position: Vec; target: Vec; fov: number };

// Toạ độ three.js (mét): camera Blender (x, y, z) -> (x, z, -y)
const VIEWS: View[] = [
  { id: "tong-the", label: "Tổng thể", position: [-25, 27, 40], target: [0, -0.6, 0.5], fov: 24 },
  { id: "tren-cao", label: "Trên cao", position: [0, 70, 0.01], target: [0, 0, 0], fov: 28 },
  { id: "kenh-rach", label: "Kênh rạch", position: [-9.5, 1.75, 7.1], target: [0, 0.55, 5.9], fov: 36 },
  { id: "can-cu", label: "Khu sạp", position: [4, 5.6, 9.5], target: [3.4, 0.9, -0.8], fov: 33 },
  { id: "can-re", label: "Bộ rễ", position: [-13.2, 1.05, 10.6], target: [-10.6, 0.35, 7], fov: 32 },
  { id: "mat-cat", label: "Mặt cắt bùn", position: [-7, 2, 30], target: [-1, -0.9, 13], fov: 24 },
];

export const PARTS = [
  { label: "Địa hình", nodes: ["TERRAIN"] },
  { label: "Rừng và rễ", nodes: ["MANGROVE_TREES", "ROOT_SYSTEM"] },
  { label: "Kênh rạch", nodes: ["WATERWAYS"] },
  { label: "Khu căn cứ", nodes: ["HISTORICAL_BASE"] },
  { label: "Xuồng", nodes: ["BOATS"] },
  { label: "Người (minh họa)", nodes: ["CHARACTERS"] },
  { label: "Đế trưng bày", nodes: ["MUSEUM_DISPLAY"] },
  { label: "Chú thích", nodes: ["LABELS"] },
];

const button = "rounded border border-vn-cream/40 px-3 py-1.5 text-sm hover:bg-vn-cream/10 aria-pressed:border-vn-gold aria-pressed:text-vn-gold";

export default function RungSacViewer() {
  // request đổi mỗi lần bấm, để bấm lại góc đang chọn vẫn đưa camera về chỗ cũ
  const [{ view, request }, setView] = useState({ view: VIEWS[0], request: 0 });
  // người minh họa ẩn mặc định
  const [hidden, setHidden] = useState<string[]>(["CHARACTERS"]);

  return (
    <section className="mt-6 space-y-3">
      <div role="group" aria-label="Góc nhìn" className="flex flex-wrap gap-2">
        {VIEWS.map((v) => (
          <button key={v.id} type="button" aria-pressed={v.id === view.id} onClick={() => setView({ view: v, request: request + 1 })} className={button}>
            {v.label}
          </button>
        ))}
      </div>
      <div className="flex flex-wrap gap-4 text-sm">
        {PARTS.map((p) => (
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
      <div role="img" aria-label={`Mô hình 3D: Chiến khu Rừng Sác, ${view.label.toLowerCase()}`} className="relative h-[65vh] w-full overflow-hidden rounded bg-[#b4bcc2]">
        <RungSacScene view={view} request={request} hidden={hidden} />
      </div>
      <p className="text-xs text-vn-cream/60">
        Kéo để xoay, cuộn hoặc chụm hai ngón để phóng to, chuột phải hoặc hai ngón để di chuyển. Lần đầu tải khoảng 5 MB.
      </p>
    </section>
  );
}
