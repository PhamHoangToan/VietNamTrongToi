import ModelCanvas from "@/components/3d/scenes/ModelCanvas";
import ContentNotes from "@/components/ui/ContentNotes";
import SourceList from "@/components/ui/SourceList";
import { allArtifacts, cultureTopics } from "@/lib/culture";
import { isConfirmed, statusLabelVi } from "@/lib/verification";

export const metadata = { title: "TP. Hồ Chí Minh trong văn hóa" };

// Mô hình do chủ dự án tự dựng bằng Blender (thư mục VIET_NAM_TRONG_TOI), đã nén texture; chỉ mang tính diễn họa.
const M = "/assets/models/artifacts/";
const MODELS: Record<string, { url: string; label: string }[]> = {
  "trong-dong-dong-son": [{ url: M + "trong-dong.glb", label: "Trống đồng" }],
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
                  <div className="grid gap-3 sm:grid-cols-2">
                    {MODELS[a.id].map((m) => (
                      <figure key={m.url}>
                        <ModelCanvas url={m.url} label={`Mô hình 3D: ${m.label}`} />
                        <figcaption className="mt-1 text-xs text-vn-cream/70">{m.label}</figcaption>
                      </figure>
                    ))}
                  </div>
                  <p className="mt-1 text-xs text-vn-cream/60">
                    Mô hình 3D do chủ dự án tự dựng, mang tính diễn họa, không phải bản quét hiện vật. Kéo để xoay.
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
