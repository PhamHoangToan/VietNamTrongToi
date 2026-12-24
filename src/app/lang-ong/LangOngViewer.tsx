"use client";
import dynamic from "next/dynamic";
import { useState } from "react";

const LangOngScene = dynamic(() => import("./LangOngScene"), {
  ssr: false,
  loading: () => <div role="status" className="grid h-full place-items-center text-sm text-vn-deep">Đang tải mô hình…</div>,
});

type Vec = [number, number, number];
export type View = { id: string; label: string; position: Vec; target: Vec; fov: number; inside?: boolean };

// toạ độ three.js, tính từ máy quay trong tệp Blender
const OUTSIDE: View[] = [
  { id: "tong-quan", label: "Toàn cảnh", position: [-75, 85, 95], target: [20, 0, 5], fov: 35 },
  { id: "tam-quan", label: "Cổng tam quan", position: [16.8, 4, 100], target: [13.8, 3, 79], fov: 37 },
  { id: "nha-bia", label: "Nhà bia", position: [-10.7, 4, 28.5], target: [-7.5, 2.2, 13], fov: 46 },
  { id: "mo", label: "Khu mộ", position: [5.1, 9, 19], target: [0.5, 1, -0.9], fov: 48 },
  { id: "dien", label: "Khu miếu thờ", position: [-8, 30, -10], target: [15, 3, -26], fov: 51 },
];
const INSIDE: View[] = [
  { id: "tien-dien", label: "Trong tiền điện", position: [10.3, 2, -17.8], target: [14, 2.55, -24.3], fov: 71, inside: true },
  { id: "trung-dien", label: "Trong trung điện", position: [18.7, 2.3, -30], target: [20.8, 1.7, -37.6], fov: 71, inside: true },
  { id: "chinh-dien", label: "Trong chính điện", position: [23.8, 2.1, -41.2], target: [26.5, 1.9, -45.9], fov: 51, inside: true },
];
const FESTIVAL: View[] = [
  { id: "le-san", label: "Sân lễ", position: [-1.3, 3, -10.7], target: [8.8, 1.6, -14.6], fov: 55 },
  { id: "le-hat-boi", label: "Sân khấu hát bội", position: [13.6, 2.6, -23.6], target: [10.5, 2, -18.2], fov: 59, inside: true },
];

export const PARTS = [
  { id: "cong", label: "Cổng tam quan" },
  { id: "nha-bia", label: "Nhà bia" },
  { id: "mo", label: "Khu mộ" },
  { id: "dien", label: "Miếu thờ" },
  { id: "canh-quan", label: "Cảnh quan, tường bao" },
];

const button = "rounded border border-vn-cream/40 px-3 py-1.5 text-sm hover:bg-vn-cream/10 aria-pressed:border-vn-gold aria-pressed:text-vn-gold";

export default function LangOngViewer() {
  // request đổi mỗi lần bấm, để bấm lại góc đang chọn vẫn đưa camera về chỗ cũ
  const [{ view, request }, setView] = useState({ view: OUTSIDE[0], request: 0 });
  const [festival, setFestival] = useState(false);
  const [hidden, setHidden] = useState<string[]>([]);
  const views = [...OUTSIDE, ...INSIDE, ...(festival ? FESTIVAL : [])];
  const go = (v: View) => setView({ view: v, request: request + 1 });

  return (
    <section className="mt-6 space-y-3">
      <div role="group" aria-label="Góc nhìn" className="flex flex-wrap gap-2">
        {views.map((v) => (
          <button key={v.id} type="button" aria-pressed={v.id === view.id} onClick={() => go(v)} className={button}>
            {v.label}
          </button>
        ))}
      </div>
      <div className="flex flex-wrap items-center gap-4 text-sm">
        <button
          type="button"
          aria-pressed={festival}
          onClick={() => {
            setFestival(!festival);
            go(festival ? OUTSIDE[0] : FESTIVAL[0]);
          }}
          className={button}
        >
          Lễ Khai hạ – Cầu an
        </button>
        {PARTS.map((p) => (
          <label key={p.id} className="flex items-center gap-2">
            <input type="checkbox" checked={!hidden.includes(p.id)} onChange={(e) => setHidden(e.target.checked ? hidden.filter((n) => n !== p.id) : [...hidden, p.id])} />{" "}
            {p.label}
          </label>
        ))}
      </div>
      {festival && (
        <p aria-live="polite" className="rounded border border-vn-gold/50 px-3 py-2 text-sm">
          Trang hoàng lễ Khai hạ – Cầu an (mùng 7 Tết) minh họa theo ảnh báo chí; vị trí đồ lễ là ước lượng, không dựng người và trang phục.
        </p>
      )}
      <div role="img" aria-label={`Mô hình 3D: Lăng Ông Bà Chiểu, ${view.label.toLowerCase()}`} className="relative h-[65vh] w-full overflow-hidden rounded bg-[#b9c2cc]">
        <LangOngScene view={view} request={request} festival={festival} hidden={hidden} />
      </div>
      <p className="text-xs text-vn-cream/60">Kéo để xoay, cuộn hoặc chụm hai ngón để phóng to, chuột phải hoặc hai ngón để di chuyển. Lần đầu tải khoảng 15 MB (điện thoại khoảng 5 MB).</p>
    </section>
  );
}
