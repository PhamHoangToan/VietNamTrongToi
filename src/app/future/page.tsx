import ContentNotes from "@/components/ui/ContentNotes";
import SourceList from "@/components/ui/SourceList";
import FutureTimeline from "@/components/ui/FutureTimeline";
import { futureTopics } from "@/lib/future";

export const metadata = { title: "TP. Hồ Chí Minh trong tương lai" };

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-3xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">TP. Hồ Chí Minh trong tương lai</h1>
      <p className="mt-2 rounded bg-vn-cream/10 p-3 text-base text-vn-cream/95">
        Trang này chỉ nêu mục tiêu, cam kết và kế hoạch trong văn bản chính thức của Đảng và Chính phủ về TP. Hồ Chí Minh. Đó là
        điều được đặt ra, không phải kết quả đã đạt. Không có hình ảnh dự báo hay minh họa tưởng tượng.
      </p>
      <FutureTimeline
        items={futureTopics.flatMap((t) => (t.milestones ?? []).map((m) => ({ ...m, topicId: t.id, topicTitle: t.titleVi })))}
      />
      <h2 className="mt-8 text-2xl font-bold text-vn-gold">Các văn bản</h2>
      <ul className="mt-4 space-y-5">
        {futureTopics.map((t) => (
          <li key={t.id} id={t.id} className="scroll-mt-24 rounded bg-vn-deep/70 p-4">
            <p className="text-sm font-bold text-vn-gold">{t.docType}</p>
            <h2 className="text-xl font-bold">{t.titleVi}</h2>
            <p className="mt-2 text-base leading-relaxed text-vn-cream/90">{t.description}</p>
            <h3 className="mt-3 text-base font-bold">Mục tiêu chính thức</h3>
            <ul className="mt-1 list-disc space-y-1 pl-5 text-base text-vn-cream/90">
              {t.officialTargets.map((g) => (
                <li key={g}>{g}</li>
              ))}
            </ul>
            <ContentNotes notes={t.contentNotes} />
            <div className="mt-2 text-vn-cream/95">
              <SourceList sources={t.sources} />
            </div>
          </li>
        ))}
      </ul>
    </main>
  );
}
