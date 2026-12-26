"use client";
import { useState } from "react";
import Link from "next/link";
import SourceList from "@/components/ui/SourceList";
import { useMapStore } from "@/store/useMapStore";
import type { HistoryPeriod } from "@/types/data";

// Dòng thời gian: chọn một mốc để xem chi tiết; nếu mốc gắn với địa danh thì mở pin trong /space.
export default function HistoryTimeline({ periods, locationTitles }: { periods: HistoryPeriod[]; locationTitles: Record<string, string> }) {
  const [i, setI] = useState(0);
  const setSelected = useMapStore((s) => s.setSelected);
  const p = periods[i];
  const locTitle = p.relatedLocationId ? locationTitles[p.relatedLocationId] : null;

  return (
    <div>
      <ol className="flex gap-2 overflow-x-auto pb-2" aria-label="Các mốc lịch sử">
        {periods.map((x, k) => (
          <li key={x.id} className="shrink-0">
            <button
              type="button"
              onClick={() => setI(k)}
              aria-current={k === i}
              className={`rounded border px-3 py-1.5 text-base font-bold ${k === i ? "border-vn-gold bg-vn-gold text-vn-deep" : "border-vn-gold/50 text-vn-gold hover:bg-vn-gold/10"}`}
            >
              {x.period}
            </button>
          </li>
        ))}
      </ol>

      <article aria-live="polite" className="mt-3 rounded bg-vn-deep/80 p-5">
        <p className="text-base font-bold text-vn-gold">{p.period}</p>
        <h3 className="text-xl font-bold">{p.titleVi}</h3>
        <p className="mt-2 leading-relaxed text-vn-cream/90">{p.description}</p>
        {locTitle && p.relatedLocationId && (
          <p className="mt-3 text-base">
            Địa danh liên quan:{" "}
            <Link href="/space" onClick={() => setSelected(p.relatedLocationId)} className="underline hover:text-vn-gold">
              {locTitle} (xem trên bản đồ)
            </Link>
          </p>
        )}
        {p.contentNotes.length > 0 && (
          <div className="mt-3 rounded bg-vn-cream/10 p-2 text-sm text-vn-cream/95">
            <strong>Lưu ý về dữ liệu</strong>
            <ul className="list-disc pl-4">
              {p.contentNotes.map((n) => (
                <li key={n}>{n}</li>
              ))}
            </ul>
          </div>
        )}
        <div className="mt-3 text-vn-cream/95">
          <SourceList sources={p.sources} />
        </div>
        <div className="mt-4 flex justify-between text-base">
          <button type="button" disabled={i === 0} onClick={() => setI(i - 1)} className="rounded border border-vn-cream/40 px-3 py-1 hover:bg-vn-cream/10 disabled:opacity-40">
            ← Mốc trước
          </button>
          <span className="text-vn-cream/90">
            {i + 1} / {periods.length}
          </span>
          <button type="button" disabled={i === periods.length - 1} onClick={() => setI(i + 1)} className="rounded border border-vn-cream/40 px-3 py-1 hover:bg-vn-cream/10 disabled:opacity-40">
            Mốc sau →
          </button>
        </div>
      </article>
    </div>
  );
}
