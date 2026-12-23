"use client";
import dynamic from "next/dynamic";
import { useState } from "react";

const DinhScene = dynamic(() => import("./DinhScene"), {
  ssr: false,
  loading: () => <div role="status" className="grid h-full place-items-center text-sm text-vn-cream/60">Đang tải mô hình…</div>,
});

type Vec = [number, number, number];
export type View = { id: string; label: string; position: Vec; target: Vec; fov: number; room?: string };

// Toạ độ three.js (mét): camera Blender (x, y, z) -> (x, z, -y)
const OUTSIDE: View[] = [
  { id: "chinh-dien", label: "Chính diện", position: [0, 14, 105], target: [0, 10, 0], fov: 40 },
  { id: "trai", label: "3/4 trái", position: [-48, 28, 92], target: [0, 8, -10], fov: 40 },
  { id: "phai", label: "3/4 phải", position: [70, 25, 80], target: [0, 8, -10], fov: 40 },
  { id: "tren-cao", label: "Trên cao", position: [-60, 150, 190], target: [0, 0, 20], fov: 40 },
  { id: "mat-sau", label: "Mặt sau", position: [80, 38, -115], target: [0, 7, -42], fov: 40 },
  { id: "lam", label: "Cận lam đá", position: [-30, 11, 30], target: [-18, 12, 0], fov: 40 },
];
// room = tiền tố tên node trong noi-that.glb (tên collection bên Blender)
const ROOMS: View[] = [
  { id: "sanh", label: "Sảnh cầu thang", room: "INT_SanhCauThang", position: [0, 4.6, 0.6], target: [0, 4.7, -10], fov: 40 },
  { id: "khanh-tiet", label: "Phòng khánh tiết", room: "INT_PhongKhanhTiet", position: [0, 14.2, -2.8], target: [0, 13.2, -13], fov: 43 },
  { id: "noi-cac", label: "Phòng họp nội các", room: "INT_PhongHopNoiCac", position: [24, 4.3, -3.1], target: [24, 2.9, -13], fov: 46 },
  { id: "dai-yen", label: "Phòng đại yến", room: "INT_PhongDaiYen", position: [-25, 4.4, -3.2], target: [-25, 3.4, -14], fov: 46 },
  { id: "ham", label: "Phòng thông tin dưới hầm", room: "INT_PhongLichSu", position: [0.6, -3.1, -7.6], target: [-0.2, -4, -14], fov: 54 },
];

const button = "rounded border border-vn-cream/40 px-3 py-1.5 text-sm hover:bg-vn-cream/10 aria-pressed:border-vn-gold aria-pressed:text-vn-gold";

export default function DinhViewer() {
  // request đổi mỗi lần bấm, để bấm lại góc đang chọn vẫn đưa camera về chỗ cũ
  const [{ view, request }, setView] = useState({ view: OUTSIDE[1], request: 0 });
  const [building, setBuilding] = useState(true);
  const [grounds, setGrounds] = useState(true);

  const group = (label: string, views: View[]) => (
    <div role="group" aria-label={label} className="flex flex-wrap items-center gap-2">
      <span className="w-20 text-sm font-bold">{label}</span>
      {views.map((v) => (
        <button key={v.id} type="button" aria-pressed={v.id === view.id} onClick={() => setView({ view: v, request: request + 1 })} className={button}>
          {v.label}
        </button>
      ))}
    </div>
  );

  return (
    <section className="mt-6 space-y-3">
      {group("Bên ngoài", OUTSIDE)}
      {group("Bên trong", ROOMS)}
      {!view.room && (
        <div className="flex flex-wrap gap-4 text-sm">
          <label className="flex items-center gap-2">
            <input type="checkbox" checked={building} onChange={(e) => setBuilding(e.target.checked)} /> Tòa nhà
          </label>
          <label className="flex items-center gap-2">
            <input type="checkbox" checked={grounds} onChange={(e) => setGrounds(e.target.checked)} /> Khuôn viên
          </label>
        </div>
      )}
      <div role="img" aria-label={`Mô hình 3D: Dinh Độc Lập, ${view.label.toLowerCase()}`} className="relative h-[65vh] w-full overflow-hidden rounded bg-[#9db8d6]">
        <DinhScene view={view} request={request} building={building} grounds={grounds} />
      </div>
      <p className="text-xs text-vn-cream/60">
        Kéo để xoay, cuộn hoặc chụm hai ngón để phóng to, chuột phải hoặc hai ngón để di chuyển. Lần đầu tải khoảng 9 MB; xem nội thất tải thêm khoảng 3 MB.
      </p>
    </section>
  );
}
