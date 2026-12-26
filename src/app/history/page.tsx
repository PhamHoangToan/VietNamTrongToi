import SourceList from "@/components/ui/SourceList";
import { historyFigures, historyPeriods } from "@/lib/history";
import { allLocations } from "@/lib/locations";
import HistoryTimeline from "@/components/ui/HistoryTimeline";

export const metadata = { title: "TP. Hồ Chí Minh trong lịch sử" };

function Notes({ notes }: { notes: string[] }) {
  if (notes.length === 0) return null;
  return (
    <div className="mt-3 rounded bg-vn-cream/10 p-2 text-sm text-vn-cream/95">
      <strong>Lưu ý về dữ liệu</strong>
      <ul className="list-disc pl-4">
        {notes.map((n) => (
          <li key={n}>{n}</li>
        ))}
      </ul>
    </div>
  );
}

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-3xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">TP. Hồ Chí Minh trong lịch sử</h1>
      <p className="mt-2 text-base text-vn-cream/90">
        {historyPeriods.length} mốc và {historyFigures.length} nhân vật gắn với TP. Hồ Chí Minh, mỗi mục kèm nguồn. Đây là phần chọn lọc, không phải toàn bộ lịch sử.
      </p>

      <h2 className="mt-8 text-2xl font-bold text-vn-gold">Các giai đoạn</h2>
      <div className="mt-4">
        <HistoryTimeline periods={historyPeriods} locationTitles={Object.fromEntries(allLocations.map((l) => [l.id, l.titleVi]))} />
      </div>

      <h2 className="mt-10 text-2xl font-bold text-vn-gold">Nhân vật</h2>
      <ul className="mt-4 grid gap-4 sm:grid-cols-2">
        {historyFigures.map((f) => (
          <li key={f.id} className="rounded bg-vn-deep/70 p-4">
            <h3 className="text-lg font-bold">{f.titleVi}</h3>
            <p className="text-base text-vn-gold">{f.role}</p>
            <p className="mt-2 text-base leading-relaxed text-vn-cream/90">{f.description}</p>
            <Notes notes={f.contentNotes} />
            <div className="mt-2 text-vn-cream/95">
              <SourceList sources={f.sources} />
            </div>
          </li>
        ))}
      </ul>
    </main>
  );
}
