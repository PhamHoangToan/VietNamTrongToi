import ModelCanvas from "@/components/3d/scenes/ModelCanvas";
import ContentNotes from "@/components/ui/ContentNotes";
import SourceList from "@/components/ui/SourceList";
import { allArtifacts, cultureTopics } from "@/lib/culture";
import { isConfirmed, statusLabelVi } from "@/lib/verification";

export const metadata = { title: "TP. Hồ Chí Minh trong văn hóa" };

// Mô hình do dự án tự dựng bằng Blender (scripts/models/build_models.py), chỉ mang tính diễn họa.
const MODELS: Record<string, string> = {
  "trong-dong-dong-son": "/assets/models/artifacts/trong-dong.glb",
  "non-la": "/assets/models/artifacts/non-la.glb",
  "ao-dai": "/assets/models/artifacts/ao-dai.glb",
  "dan-bau": "/assets/models/artifacts/dan-bau.glb",
  "gom-bat-trang": "/assets/models/artifacts/gom-bat-trang.glb",
  "thuyen-thung": "/assets/models/artifacts/thuyen-thung.glb",
};

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-3xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">TP. Hồ Chí Minh trong văn hóa</h1>
      <p className="mt-2 text-sm text-vn-cream/70">
        {allArtifacts.length} biểu tượng văn hóa chung của Việt Nam (không riêng TP. Hồ Chí Minh) và {cultureTopics.length} di sản gắn với thành phố hoặc vùng Nam Bộ, mỗi mục kèm nguồn. Chưa có hình ảnh được cấp phép; các biểu tượng có mô hình 3D diễn họa tự dựng, các mục còn lại chỉ có chữ.
      </p>

      <h2 className="mt-8 text-2xl font-bold text-vn-gold">Biểu tượng văn hóa Việt Nam</h2>
      <ul className="mt-4 space-y-4">
        {allArtifacts.map((a) => {
          const ok = isConfirmed(a.status);
          return (
            <li key={a.id} className="rounded bg-vn-deep/70 p-4">
              <h3 className="text-lg font-bold">{a.titleVi}</h3>
              {a.origin && <p className="text-sm text-vn-gold">{a.origin}</p>}
              {ok && a.description ? (
                <>
                  <p className="mt-2 text-sm leading-relaxed text-vn-cream/90">{a.description}</p>
                  {a.significance && (
                    <p className="mt-2 text-sm leading-relaxed text-vn-cream/90">
                      <strong>Ý nghĩa: </strong>
                      {a.significance}
                    </p>
                  )}
                </>
              ) : (
                <p className="mt-2 text-sm text-vn-cream/70">
                  Chưa có nội dung được kiểm chứng (trạng thái: {statusLabelVi[a.status]}).
                </p>
              )}
              <ContentNotes notes={a.contentNotes} />
              {MODELS[a.id] ? (
                <div className="mt-3">
                  <ModelCanvas url={MODELS[a.id]} label={`Mô hình 3D diễn họa: ${a.titleVi}`} />
                  <p className="mt-1 text-xs text-vn-cream/60">
                    Mô hình diễn họa đơn giản do dự án tự dựng, không phải bản quét hay bản sao chính xác của hiện vật; hoa
                    văn chỉ mang tính gợi hình. Kéo để xoay.
                  </p>
                </div>
              ) : (
                <p className="mt-2 text-xs text-vn-cream/60">Mô hình 3D và hình ảnh: chưa có.</p>
              )}
              <div className="mt-2 text-vn-cream/80">
                <SourceList sources={a.sources} />
              </div>
            </li>
          );
        })}
      </ul>

      <h2 className="mt-10 text-2xl font-bold text-vn-gold">Di sản văn hóa phi vật thể</h2>
      <ul className="mt-4 grid gap-4 sm:grid-cols-2">
        {cultureTopics.map((t) => (
          <li key={t.id} className="rounded bg-vn-deep/70 p-4">
            <h3 className="text-lg font-bold">{t.titleVi}</h3>
            <p className="text-xs text-vn-gold">{t.tag}</p>
            <p className="mt-2 text-sm leading-relaxed text-vn-cream/90">{t.description}</p>
            <ContentNotes notes={t.contentNotes} />
            <div className="mt-2 text-vn-cream/80">
              <SourceList sources={t.sources} />
            </div>
          </li>
        ))}
      </ul>
    </main>
  );
}
