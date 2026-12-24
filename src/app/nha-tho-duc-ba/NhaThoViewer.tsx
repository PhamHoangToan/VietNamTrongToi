"use client";
import dynamic from "next/dynamic";
import { useState } from "react";

const NhaThoScene = dynamic(() => import("./NhaThoScene"), {
  ssr: false,
  loading: () => <div role="status" className="grid h-full place-items-center text-sm text-vn-deep">Đang tải mô hình…</div>,
});

type Vec = [number, number, number];
export type View = { id: string; label: string; position: Vec; target: Vec; fov: number; inside?: boolean; only?: string };

// toạ độ three.js = (x, z, -y) của Blender; mặt tiền nhìn về +Z
const VIEWS: View[] = [
  { id: "toan-canh", label: "Toàn cảnh", position: [-90, 85, 185], target: [0, 12, 45], fov: 35 },
  { id: "chinh-dien", label: "Chính diện", position: [0, 26, 180], target: [0, 29, 45], fov: 26 },
  { id: "goc-45", label: "Góc 45°", position: [95, 45, 140], target: [0, 22, 20], fov: 32 },
  { id: "thap", label: "Chỉ hai tháp chuông", position: [52, 48, 130], target: [0, 32, 42], fov: 32, only: "thap" },
  { id: "mat-tien", label: "Chi tiết mặt tiền", position: [13, 12, 82], target: [0, 13, 46], fov: 40 },
  { id: "hoa-hong", label: "Cửa hoa hồng", position: [0, 18, 66], target: [0, 17.6, 46], fov: 32 },
  { id: "mat-ben", label: "Mặt bên và mái", position: [120, 55, 15], target: [0, 14, 0], fov: 35 },
  { id: "hau-cung", label: "Hậu cung", position: [55, 35, -110], target: [0, 12, -25], fov: 35 },
  { id: "tuong", label: "Tượng Đức Mẹ", position: [-6, 7, 100], target: [0, 4.6, 90], fov: 40 },
  { id: "gian-giua", label: "Trong: gian giữa", position: [0, 3.2, 35.5], target: [0, 10, -20], fov: 68, inside: true },
  { id: "cung-thanh", label: "Trong: cung thánh", position: [0, 4.5, -6], target: [0, 8.5, -33], fov: 55, inside: true },
  { id: "tuong-ben", label: "Trong: kính màu", position: [1.5, 3, 24], target: [-9.8, 4.5, 19], fov: 60, inside: true },
];

export const PARTS = [
  { id: "than", label: "Thân nhà thờ và mái" },
  { id: "thap", label: "Tháp chuông" },
  { id: "mat-tien", label: "Mặt tiền" },
  { id: "tuong", label: "Tượng Đức Mẹ và bệ" },
  { id: "canh-quan", label: "Cảnh quan" },
];

const button = "rounded border border-vn-cream/40 px-3 py-1.5 text-sm hover:bg-vn-cream/10 aria-pressed:border-vn-gold aria-pressed:text-vn-gold";

export default function NhaThoViewer() {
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
      {!view.inside && !view.only && (
        <div className="flex flex-wrap items-center gap-4 text-sm">
          {PARTS.map((p) => (
            <label key={p.id} className="flex items-center gap-2">
              <input type="checkbox" checked={!hidden.includes(p.id)} onChange={(e) => setHidden(e.target.checked ? hidden.filter((n) => n !== p.id) : [...hidden, p.id])} />{" "}
              {p.label}
            </label>
          ))}
        </div>
      )}
      <div role="img" aria-label={`Mô hình 3D: Nhà thờ Đức Bà Sài Gòn, ${view.label.toLowerCase()}`} className={`relative h-[65vh] w-full overflow-hidden rounded ${view.inside ? "bg-[#1d140b]" : "bg-[#b9c2cc]"}`}>
        <NhaThoScene view={view} request={request} hidden={hidden} />
      </div>
      <p className="text-xs text-vn-cream/60">
        Kéo để xoay, cuộn hoặc chụm hai ngón để phóng to, chuột phải hoặc hai ngón để di chuyển. Lần đầu tải khoảng 4 MB (điện thoại khoảng 2 MB); xem bên trong tải thêm khoảng 1,5 MB.
      </p>
    </section>
  );
}
