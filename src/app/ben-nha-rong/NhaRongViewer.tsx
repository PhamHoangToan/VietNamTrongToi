"use client";
import { useState } from "react";
import ModelCanvas from "@/components/3d/scenes/ModelCanvas";

const MODELS = [
  { id: "nam-1911", label: "Năm 1911" },
  { id: "hien-nay", label: "Ngày nay" },
];

export default function NhaRongViewer() {
  const [current, setCurrent] = useState(MODELS[0]);
  const button = "rounded border border-vn-cream/40 px-3 py-1.5 text-sm hover:bg-vn-cream/10 aria-pressed:border-vn-gold aria-pressed:text-vn-gold";
  return (
    <section className="mt-6">
      <div role="group" aria-label="Chọn thời kỳ" className="flex flex-wrap gap-2">
        {MODELS.map((m) => (
          <button key={m.id} type="button" aria-pressed={m.id === current.id} onClick={() => setCurrent(m)} className={button}>
            {m.label}
          </button>
        ))}
      </div>
      <div className="mt-3">
        <ModelCanvas key={current.id} url={`/assets/models/ben-nha-rong/${current.id}.glb?v=2`} label={`Mô hình 3D: Bến Nhà Rồng, ${current.label.toLowerCase()}`} explore />
      </div>
      <p className="mt-1 text-xs text-vn-cream/60">Kéo để xoay, cuộn hoặc chụm hai ngón để phóng to, chuột phải hoặc hai ngón để di chuyển.</p>
    </section>
  );
}
