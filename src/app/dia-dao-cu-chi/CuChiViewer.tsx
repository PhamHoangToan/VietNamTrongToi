"use client";
import dynamic from "next/dynamic";
import { useState } from "react";

const CuChiScene = dynamic(() => import("./CuChiScene"), {
  ssr: false,
  loading: () => <div role="status" className="grid h-full place-items-center text-sm text-vn-cream/60">Đang tải mô hình…</div>,
});

type Vec = [number, number, number];
export type View = { id: string; label: string; position: Vec; target: Vec; fov: number; inside?: boolean; ben?: "ben-duoc" | "ben-dinh" };
export type Show = { soil: boolean; levels: boolean[]; lidsOpen: boolean };

// Toạ độ three.js (mét): camera Blender (x, y, z) -> (x, z, -y)
const GROUPS: { label: string; views: View[] }[] = [
  {
    label: "Toàn cảnh",
    views: [
      { id: "cat-lop", label: "Cắt lớp", position: [-13, 7, 44], target: [0, -4.2, -2], fov: 24 },
      { id: "mat-dat", label: "Mặt đất", position: [-19, 13, 20], target: [0, 0, -5], fov: 29 },
      { id: "tren-cao", label: "Trên cao", position: [0, 60, -6.5], target: [0, 0, -6.51], fov: 23 },
    ],
  },
  {
    label: "Dưới đất",
    views: [
      { id: "tang-1", label: "Tầng 1", position: [-6.5, -2.7, 19], target: [-6.5, -2.7, 0], fov: 24 },
      { id: "tang-2", label: "Tầng 2", position: [2.5, -5.7, 22], target: [2.5, -5.7, 0], fov: 24 },
      { id: "tang-3", label: "Tầng 3", position: [1, -9, 22], target: [1, -9, 0], fov: 24 },
      { id: "buong-hop", label: "Buồng họp", position: [-0.6, -5.3, 6.5], target: [1.1, -6, -1], fov: 25 },
      { id: "trong-ham", label: "Trong hầm", position: [-0.55, -2.95, -0.75], target: [0.2, -3.1, -2.6], fov: 65, inside: true },
    ],
  },
  {
    label: "Miệng hầm",
    views: [
      { id: "tu-tren", label: "Từ trên", position: [-13.5, 3.2, 3.8], target: [-11, -0.3, -0.5], fov: 25 },
      { id: "tu-duoi", label: "Từ dưới", position: [-11, -3.35, 0.12], target: [-11, -0.5, -0.04], fov: 45, inside: true },
    ],
  },
  {
    label: "Trưng bày",
    views: [
      { id: "ben-duoc", label: "Bến Dược", position: [38, 12, 17], target: [45, 0, 0.5], fov: 28, ben: "ben-duoc" },
      { id: "ben-dinh", label: "Bến Đình", position: [63, 12, 17], target: [70, 0, 0.5], fov: 28, ben: "ben-dinh" },
    ],
  },
];

const button = "rounded border border-vn-cream/40 px-3 py-1.5 text-sm hover:bg-vn-cream/10 aria-pressed:border-vn-gold aria-pressed:text-vn-gold";

export default function CuChiViewer() {
  // request đổi mỗi lần bấm, để bấm lại góc đang chọn vẫn đưa camera về chỗ cũ
  const [{ view, request }, setView] = useState({ view: GROUPS[0].views[0], request: 0 });
  const [show, setShow] = useState<Show>({ soil: true, levels: [true, true, true], lidsOpen: true });

  const check = (label: string, checked: boolean, change: (v: boolean) => void) => (
    <label key={label} className="flex items-center gap-2">
      <input type="checkbox" checked={checked} onChange={(e) => change(e.target.checked)} /> {label}
    </label>
  );

  return (
    <section className="mt-6 space-y-3">
      {GROUPS.map((g) => (
        <div key={g.label} role="group" aria-label={g.label} className="flex flex-wrap items-center gap-2">
          <span className="w-24 text-sm font-bold">{g.label}</span>
          {g.views.map((v) => (
            <button key={v.id} type="button" aria-pressed={v.id === view.id} onClick={() => setView({ view: v, request: request + 1 })} className={button}>
              {v.label}
            </button>
          ))}
        </div>
      ))}
      {!view.ben && !view.inside && (
        <div className="flex flex-wrap gap-4 text-sm">
          {check("Đất và rừng", show.soil, (soil) => setShow({ ...show, soil }))}
          {show.levels.map((on, i) => check(`Tầng ${i + 1}`, on, (v) => setShow({ ...show, levels: show.levels.map((o, j) => (j === i ? v : o)) })))}
          {check("Mở nắp hầm", show.lidsOpen, (lidsOpen) => setShow({ ...show, lidsOpen }))}
        </div>
      )}
      <div role="img" aria-label={`Mô hình 3D: Địa đạo Củ Chi, ${view.label.toLowerCase()}`} className="relative h-[65vh] w-full overflow-hidden rounded bg-[#aab4bd]">
        <CuChiScene view={view} request={request} show={show} />
      </div>
      <p className="text-xs text-vn-cream/60">
        Kéo để xoay, cuộn hoặc chụm hai ngón để phóng to, chuột phải hoặc hai ngón để di chuyển. Lần đầu tải khoảng 11 MB; mỗi bục Bến Dược, Bến Đình tải thêm khoảng 1 MB.
      </p>
    </section>
  );
}
