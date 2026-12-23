"use client";
import { useState } from "react";
import ModelCanvas from "@/components/3d/scenes/ModelCanvas";

const MODELS = [
  { id: "con-dao-overview", label: "Sa bàn" },
  { id: "trai-2", label: "Trại 2" },
  { id: "tiger-cage", label: "Chuồng cọp" },
  { id: "cau-tau", label: "Cầu Tàu" },
  { id: "hang-duong-cemetery", label: "Nghĩa trang Hàng Dương" },
];

export default function ConDaoViewer() {
  const [current, setCurrent] = useState(MODELS[0]);
  const [noRoof, setNoRoof] = useState(false);
  const hasRoof = current.id === "trai-2" || current.id === "tiger-cage";
  const button = "rounded border border-vn-cream/40 px-3 py-1.5 text-sm hover:bg-vn-cream/10 aria-pressed:border-vn-gold aria-pressed:text-vn-gold";
  return (
    <section className="mt-6">
      <div role="group" aria-label="Chọn khu" className="flex flex-wrap gap-2">
        {MODELS.map((m) => (
          <button key={m.id} type="button" aria-pressed={m.id === current.id} onClick={() => setCurrent(m)} className={button}>
            {m.label}
          </button>
        ))}
        {hasRoof && (
          <button type="button" aria-pressed={noRoof} onClick={() => setNoRoof(!noRoof)} className={`${button} ml-auto`}>
            Bỏ mái
          </button>
        )}
      </div>
      <div className="mt-3">
        <ModelCanvas
          key={current.id}
          url={`/assets/models/con-dao/${current.id}.glb?v=3`}
          label={`Mô hình 3D: ${current.label}`}
          explore
          hide={hasRoof && noRoof ? "ROOF" : undefined}
        />
      </div>
      <p className="mt-1 text-xs text-vn-cream/60">Kéo để xoay, cuộn hoặc chụm hai ngón để phóng to, chuột phải hoặc hai ngón để di chuyển.</p>
    </section>
  );
}
