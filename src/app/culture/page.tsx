import { preload } from "react-dom";
import ModelCanvas from "@/components/3d/scenes/ModelCanvas";
import ContentNotes from "@/components/ui/ContentNotes";
import SourceList from "@/components/ui/SourceList";
import { allArtifacts, cultureTopics } from "@/lib/culture";
import { isConfirmed, statusLabelVi } from "@/lib/verification";

export const metadata = { title: "TP. Hồ Chí Minh trong văn hóa" };

// Mô hình do chủ dự án tự dựng bằng Blender (thư mục VIET_NAM_TRONG_TOI), đã nén texture; chỉ mang tính diễn họa.
const M = "/assets/models/artifacts/";
const MODELS: Record<string, { url: string; label: string }[]> = {
  "ao-dai": [{ url: M + "ao-dai.glb", label: "Áo dài" }],
  "dan-bau": [{ url: M + "dan-bau.glb", label: "Đàn bầu" }],
  "non-la-hue": [{ url: M + "non-la-hue.glb", label: "Nón lá Huế" }],
  "non-ngua-phu-gia": [{ url: M + "non-ngua-phu-gia.glb", label: "Nón ngựa Phú Gia" }],
  "gom-bat-trang": [
    { url: M + "gom-men-lam.glb", label: "Men lam" },
    { url: M + "gom-men-nau.glb", label: "Men nâu" },
    { url: M + "gom-men-ngoc.glb", label: "Men ngọc" },
    { url: M + "gom-men-ran.glb", label: "Men rạn" },
    { url: M + "gom-men-trang.glb", label: "Men trắng" },
  ],
};

export default function Page() {
  // Báo trình duyệt tải trước mô hình đầu tiên (nằm ngay dưới phần đầu trang).
  const first = allArtifacts.map((a) => MODELS[a.id]?.[0]?.url).find(Boolean);
  if (first) preload(first, { as: "fetch", crossOrigin: "anonymous" });
  return (
    <main className="mx-auto w-full max-w-5xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">TP. Hồ Chí Minh trong văn hóa</h1>
      <p className="mt-2 text-base text-vn-cream/90">
        {allArtifacts.length} biểu tượng văn hóa chung của Việt Nam (không riêng TP. Hồ Chí Minh) và {cultureTopics.length} di sản gắn với thành phố hoặc vùng Nam Bộ, mỗi mục kèm nguồn. Chưa có hình ảnh được cấp phép; các biểu tượng có mô hình 3D diễn họa tự dựng, các mục còn lại chỉ có chữ.
      </p>

      <h2 className="mt-8 text-2xl font-bold text-vn-gold">Biểu tượng văn hóa Việt Nam</h2>
      <ul className="mt-4 space-y-6">
        {allArtifacts.map((a) => {
          const ok = isConfirmed(a.status);
          const models = MODELS[a.id] ?? [];
          const multi = models.length > 1;
          return (
            <li key={a.id} className="rounded bg-vn-deep/70 p-5">
              <div className={multi ? "" : "grid gap-5 lg:grid-cols-[minmax(0,2fr)_minmax(0,3fr)]"}>
                {models.length === 1 && (
                  <figure>
                    <ModelCanvas url={models[0].url} label={`Mô hình 3D: ${models[0].label}`} />
                    <figcaption className="mt-1 text-sm text-vn-cream/90">
                      Mô hình 3D diễn họa do chủ dự án tự dựng, không phải bản quét hiện vật. Kéo để xoay.
                    </figcaption>
                  </figure>
                )}
                <div>
                  <h3 className="text-xl font-bold">{a.titleVi}</h3>
                  {a.origin && <p className="text-base text-vn-gold">{a.origin}</p>}
                  {ok && a.description ? (
                    <>
                      <p className="mt-2 text-base leading-relaxed text-vn-cream/90">{a.description}</p>
                      {a.significance && (
                        <p className="mt-2 text-base leading-relaxed text-vn-cream/90">
                          <strong>Ý nghĩa: </strong>
                          {a.significance}
                        </p>
                      )}
                    </>
                  ) : (
                    <p className="mt-2 text-base text-vn-cream/90">
                      Chưa có nội dung được kiểm chứng (trạng thái: {statusLabelVi[a.status]}).
                    </p>
                  )}
                  <ContentNotes notes={a.contentNotes} />
                  <div className="mt-2 text-vn-cream/95">
                    <SourceList sources={a.sources} />
                  </div>
                </div>
              </div>
              {multi && (
                <div className="mt-4">
                  <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
                    {models.map((m) => (
                      <figure key={m.url}>
                        <ModelCanvas url={m.url} label={`Mô hình 3D: ${m.label}`} />
                        <figcaption className="mt-1 text-center text-sm text-vn-cream/90">{m.label}</figcaption>
                      </figure>
                    ))}
                  </div>
                  <p className="mt-1 text-sm text-vn-cream/90">
                    Mô hình 3D diễn họa do chủ dự án tự dựng, không phải bản quét hiện vật. Kéo để xoay.
                  </p>
                </div>
              )}
              {models.length === 0 && <p className="mt-2 text-sm text-vn-cream/90">Mô hình 3D và hình ảnh: chưa có.</p>}
            </li>
          );
        })}
      </ul>

      <h2 className="mt-10 text-2xl font-bold text-vn-gold">Di sản văn hóa phi vật thể</h2>
      <ul className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {cultureTopics.map((t) => (
          <li key={t.id} className="rounded bg-vn-deep/70 p-4">
            <h3 className="text-lg font-bold">{t.titleVi}</h3>
            <p className="text-sm text-vn-gold">{t.tag}</p>
            <p className="mt-2 text-base leading-relaxed text-vn-cream/90">{t.description}</p>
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
