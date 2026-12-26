"use client";
import { useState } from "react";

export interface TimelineItem {
  year: number;
  when: string;
  text: string;
  topicId: string;
  topicTitle: string;
}

// Dải mốc năm lấy từ chính các văn bản; chọn một năm để lọc, mặc định hiện tất cả.
export default function FutureTimeline({ items }: { items: TimelineItem[] }) {
  const years = [...new Set(items.map((i) => i.year))].sort((a, b) => a - b);
  const [year, setYear] = useState<number | null>(null);
  const shown = items.filter((i) => year === null || i.year === year).sort((a, b) => a.year - b.year); // sort ổn định: cùng năm giữ thứ tự đưa vào

  return (
    <section aria-label="Các mốc thời gian trong văn bản" className="mt-6">
      <div className="flex flex-wrap gap-2">
        {[null, ...years].map((y) => (
          <button
            key={y ?? "all"}
            type="button"
            onClick={() => setYear(y)}
            aria-pressed={year === y}
            className={`rounded border px-3 py-1 text-base font-bold ${year === y ? "border-vn-gold bg-vn-gold text-vn-deep" : "border-vn-gold/50 text-vn-gold hover:bg-vn-gold/10"}`}
          >
            {y ?? "Tất cả"}
          </button>
        ))}
      </div>
      <ol className="mt-4 space-y-3 border-l-2 border-vn-gold/50 pl-5">
        {shown.map((i) => (
          <li key={`${i.topicId}-${i.when}`}>
            <p className="text-base font-bold text-vn-gold">{i.when}</p>
            <p className="text-base leading-relaxed text-vn-cream/90">{i.text}</p>
            <a href={`#${i.topicId}`} className="text-sm underline hover:text-vn-gold">
              {i.topicTitle}
            </a>
          </li>
        ))}
      </ol>
      <p className="mt-2 text-sm text-vn-cream/90">Đây là mốc và chỉ tiêu được đặt ra trong văn bản, không phải kết quả đã đạt.</p>
    </section>
  );
}
