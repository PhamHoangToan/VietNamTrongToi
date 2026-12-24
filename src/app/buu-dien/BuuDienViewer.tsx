"use client";
import dynamic from "next/dynamic";
import { useState } from "react";

const BuuDienScene = dynamic(() => import("./BuuDienScene"), {
  ssr: false,
  loading: () => <div role="status" className="grid h-full place-items-center text-sm text-vn-deep">Đang tải mô hình…</div>,
});

type Vec = [number, number, number];
export type View = { id: string; label: string; position: Vec; target: Vec; fov: number; inside?: boolean; caption?: string };

// toạ độ three.js = (x, z, -y) của Blender; mặt tiền nhìn về +Z
const VIEWS: View[] = [
  { id: "toan-canh", label: "Toàn cảnh", position: [55, 42, 92], target: [0, 6, -12], fov: 35 },
  { id: "chinh-dien", label: "Chính diện", position: [0, 14, 112], target: [0, 11, 0], fov: 26 },
  { id: "mat-tien", label: "Chi tiết mặt tiền", position: [9, 8, 30], target: [0, 10, 0], fov: 40 },
  { id: "dong-ho", label: "Đồng hồ", position: [0, 7.5, 18], target: [0, 8.4, 0], fov: 32 },
  { id: "quang-truong", label: "Quảng trường", position: [105, 120, 150], target: [-25, 0, 25], fov: 38 },
  { id: "sanh", label: "Trong: sảnh vòm", position: [0, 4.2, -3], target: [0, 8.2, -30], fov: 68, inside: true },
  { id: "chan-dung", label: "Trong: cuối sảnh", position: [0, 5, -29], target: [0, 9, -45], fov: 55, inside: true },
  { id: "ban-do-1892", label: "Bản đồ 1892", position: [1, 4.8, -7], target: [-8, 5.2, -7], fov: 50, inside: true,
    caption: "Bản đồ “Sài Gòn và vùng phụ cận”, 1892." },
  { id: "ban-do-1936", label: "Bản đồ 1936", position: [-1, 4.8, -7], target: [8, 5.2, -7], fov: 50, inside: true,
    caption: "Bản đồ đường dây điện tín Nam Kỳ – Campuchia, 1936." },
];

export const PARTS = [
  { id: "main_building", label: "Khối nhà" },
  { id: "facade", label: "Mặt tiền" },
  { id: "clock", label: "Đồng hồ" },
  { id: "roof", label: "Mái" },
  { id: "ground", label: "Sân và cây" },
  { id: "neighbor", label: "Nhà thờ Đức Bà" },
];

const button = "rounded border border-vn-cream/40 px-3 py-1.5 text-sm hover:bg-vn-cream/10 aria-pressed:border-vn-gold aria-pressed:text-vn-gold";

export default function BuuDienViewer() {
  // request đổi mỗi lần bấm, để bấm lại góc đang chọn vẫn đưa camera về chỗ cũ
  const [{ view, request }, setView] = useState({ view: VIEWS[0], request: 0 });
  const [hidden, setHidden] = useState<string[]>([]);
  const show = (id: string) => setView((s) => ({ view: VIEWS.find((v) => v.id === id) ?? s.view, request: s.request + 1 }));

  return (
    <section className="mt-6 space-y-3">
      <div role="group" aria-label="Góc nhìn" className="flex flex-wrap gap-2">
        {VIEWS.map((v) => (
          <button key={v.id} type="button" aria-pressed={v.id === view.id} onClick={() => show(v.id)} className={button}>
            {v.label}
          </button>
        ))}
      </div>
      {!view.inside && (
        <div className="flex flex-wrap items-center gap-4 text-sm">
          {PARTS.map((p) => (
            <label key={p.id} className="flex items-center gap-2">
              <input type="checkbox" checked={!hidden.includes(p.id)} onChange={(e) => setHidden(e.target.checked ? hidden.filter((n) => n !== p.id) : [...hidden, p.id])} />{" "}
              {p.label}
            </label>
          ))}
        </div>
      )}
      <div role="img" aria-label={`Mô hình 3D: Bưu điện Trung tâm Sài Gòn, ${view.label.toLowerCase()}`} className={`relative h-[65vh] w-full overflow-hidden rounded ${view.inside ? "bg-[#1d140b]" : "bg-[#b9c2cc]"}`}>
        <BuuDienScene view={view} request={request} hidden={hidden} onPick={show} />
      </div>
      <p aria-live="polite" className="text-sm text-vn-gold">{view.caption}</p>
      <p className="text-xs text-vn-cream/60">
        Kéo để xoay, cuộn hoặc chụm hai ngón để phóng to, chuột phải hoặc hai ngón để di chuyển. Bấm vào đồng hồ, cửa chính hoặc bản đồ để xem gần. Lần đầu
        tải khoảng 1,5 MB; xem bên trong tải thêm khoảng 1 MB.
      </p>
    </section>
  );
}
