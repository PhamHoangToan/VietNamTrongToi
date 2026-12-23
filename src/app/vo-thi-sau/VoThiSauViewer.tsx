"use client";
import dynamic from "next/dynamic";
import { useState } from "react";

const VoThiSauScene = dynamic(() => import("./VoThiSauScene"), {
  ssr: false,
  loading: () => <div role="status" className="grid h-full place-items-center text-sm text-vn-deep">Đang tải mô hình…</div>,
});

type Vec = [number, number, number];
export type View = { id: string; label: string; position: Vec; target: Vec; fov: number };

// Toạ độ three.js (mét): camera Blender (x, y, z) -> (x, z, -y)
const VIEWS: View[] = [
  { id: "tong-the", label: "Toàn cảnh", position: [2, 120, 188], target: [5.7, 10, 21], fov: 25 },
  { id: "nha", label: "Nhà lưu niệm", position: [-22.4, 3.1, -1], target: [-43.6, 2.4, 4.8], fov: 27 },
  { id: "tuong", label: "Tượng đài", position: [47.3, 3.2, -9.4], target: [57.4, 4.1, 6.7], fov: 28 },
  { id: "den", label: "Đền thờ", position: [33.3, 4, 0.2], target: [53.8, 5.2, 20.7], fov: 28 },
  { id: "cong-vien", label: "Công viên", position: [-21.7, 30, -35], target: [41.9, 4, -4.9], fov: 25 },
  { id: "noi-that", label: "Nội thất nhà", position: [-43.05, 1.75, 2.83], target: [-47.88, 1.84, 5.47], fov: 49 },
  { id: "tren-cao", label: "Trên cao", position: [0, 330, 0.1], target: [0, 0, 0], fov: 17 },
];

export const PARTS = [
  { label: "Nhà lưu niệm", nodes: ["NHA_LUU_NIEM"] },
  { label: "Tượng đài", nodes: ["TUONG_DAI"] },
  { label: "Đền thờ", nodes: ["DEN_THO"] },
  { label: "Cảnh quan", nodes: ["CANH_QUAN"] },
  { label: "Đế trưng bày", nodes: ["de_trung_bay"] },
];

const button = "rounded border border-vn-cream/40 px-3 py-1.5 text-sm hover:bg-vn-cream/10 aria-pressed:border-vn-gold aria-pressed:text-vn-gold";

export default function VoThiSauViewer() {
  // request đổi mỗi lần bấm, để bấm lại góc đang chọn vẫn đưa camera về chỗ cũ
  const [{ view, request }, setView] = useState({ view: VIEWS[0], request: 0 });
  const [hidden, setHidden] = useState<string[]>([]);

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
      <div role="img" aria-label={`Mô hình 3D: Khu lưu niệm Võ Thị Sáu, ${view.label.toLowerCase()}`} className="relative h-[65vh] w-full overflow-hidden rounded bg-[#b4bcc2]">
        <VoThiSauScene view={view} request={request} hidden={hidden} />
      </div>
      <p className="text-xs text-vn-cream/60">
        Kéo để xoay, cuộn hoặc chụm hai ngón để phóng to, chuột phải hoặc hai ngón để di chuyển. Lần đầu tải khoảng 7 MB.
      </p>
    </section>
  );
}
