"use client";
import dynamic from "next/dynamic";
import { useState } from "react";

const MinhDamScene = dynamic(() => import("./MinhDamScene"), {
  ssr: false,
  loading: () => <div role="status" className="grid h-full place-items-center text-sm text-vn-deep">Đang tải mô hình…</div>,
});

type Vec = [number, number, number];
export type View = { id: string; label: string; section: string; cave?: string; position: Vec; target: Vec; fov: number };

// Toạ độ three.js: điểm Blender (x, y, z) -> (x, z, -y). Lấy theo máy quay trong blender/build_all.py.
const V = (id: string, label: string, section: string, origin: [number, number], cam: Vec, at: Vec, fov: number, cave?: string): View => ({
  id, label, section, cave, fov,
  position: [origin[0] + cam[0], cam[2], -(origin[1] + cam[1])],
  target: [origin[0] + at[0], at[2], -(origin[1] + at[1])],
});
const TONG_QUAN = V("tong-quan", "Tổng quan", "TONG_QUAN", [0, 0], [40, -56, 30], [0, -2, 0], 26);
const KHU = V("khu", "Khu đại diện", "KHU_DAI_DIEN", [70, 0], [38, -58, 34], [0, -3, 1], 23);
const CAN_CU = V("can-cu", "Căn cứ minh họa", "CAN_CU", [170, -110], [2, -16, 6], [-0.8, -0.8, 1], 33);

const NAY: View[] = [
  TONG_QUAN,
  KHU,
  V("da-che", "Đá Chẻ", "DA_CHE", [0, -110], [-17, -60, 23], [0, 0, 12.5], 27),
  V("huyen-doi", "Hang Huyện đội", "HANG", [60, -110], [-1, -13.5, 3.6], [0, 1, 1.8], 31, "HANG_HUYEN_DOI"),
  V("quan-y", "Hang Quân y", "HANG", [92, -110], [3.4, -13, 4.4], [-1, 0, 2.2], 33, "HANG_QUAN_Y"),
  V("huyen-uy", "Đường lên hang Huyện ủy", "HANG", [124, -110], [-4, -11.5, 2.6], [1.4, -2, 1.1], 37, "HANG_HUYEN_UY"),
  V("tuong-niem", "Khu tưởng niệm", "TUONG_NIEM", [240, -110], [38, -68, 32], [0, -2, 4], 26),
];

export type Mode = "nay" | "khang-chien" | "moc";
const MODES: { id: Mode; label: string; views: View[] }[] = [
  { id: "nay", label: "Hiện nay", views: NAY },
  { id: "khang-chien", label: "Căn cứ kháng chiến (1933–1975)", views: [CAN_CU, TONG_QUAN, KHU] },
  { id: "moc", label: "Dòng thời gian", views: [TONG_QUAN] },
];
export const MOCS = [
  { id: "1933", label: "7/1933", caption: "Tháng 7/1933: treo cờ Đảng trên đỉnh Chóp Mao (cờ đỏ trên mô hình đánh dấu đỉnh núi)." },
  { id: "1946", label: "2/1946", caption: "Tháng 2/1946: Tỉnh ủy Bà Rịa lập căn cứ kháng chiến tại đây. Tư liệu đã đọc không chỉ ra vị trí cụ thể nên mô hình không đánh dấu." },
  { id: "1975", label: "1933–1975", caption: "Giai đoạn 1933–1975: dãy núi được dùng làm căn cứ. Khối mô hình chỉ gồm phần nam dãy núi, không phải ranh giới căn cứ." },
];
const CAPTIONS: Record<Exclude<Mode, "moc">, string> = {
  nay: "Hiện trạng theo ảnh và bản đồ. Đường trên mô hình là đường hiện nay, không phải tuyến lịch sử.",
  "khang-chien":
    "KHÔNG GIAN TÁI DỰNG MINH HỌA – KHÔNG PHẢI BẢN PHỤC DỰNG NGUYÊN TRẠNG. Đường, biển hiệu và công trình hiện nay được ẩn; địa hình, cây cỏ mượn theo hiện nay.",
};

// tên bộ phận -> mẫu tên node trong GLB
export const PARTS = [
  { id: "dia-hinh", label: "Địa hình", match: /_(DIA_HINH|NEN)$/ },
  { id: "rung", label: "Rừng", match: /(_RUNG|_DAY_LEO|_CAY_SI)$/ },
  { id: "da", label: "Đá và hang", match: /_DA$/ },
  { id: "can-cu", label: "Đồ vật căn cứ", match: /^CC_VAT_DUNG$/, sections: ["CAN_CU"] },
  { id: "tuong-niem", label: "Công trình tưởng niệm", match: /(_CONG_TRINH|^TN_(DEN|NHA_CHUONG|CONG|COT_CO))/, sections: ["TONG_QUAN", "KHU_DAI_DIEN", "TUONG_NIEM"] },
];

const button = "rounded border border-vn-cream/40 px-3 py-1.5 text-sm hover:bg-vn-cream/10 aria-pressed:border-vn-gold aria-pressed:text-vn-gold";

export default function MinhDamViewer() {
  // request đổi mỗi lần bấm, để bấm lại góc đang chọn vẫn đưa camera về chỗ cũ
  const [{ mode, view, request }, setView] = useState({ mode: MODES[0], view: MODES[0].views[0], request: 0 });
  const [moc, setMoc] = useState(MOCS[0]);
  const [hidden, setHidden] = useState<string[]>([]);
  const parts = PARTS.filter((p) => (!p.sections || p.sections.includes(view.section)) && !(mode.id !== "nay" && p.id === "tuong-niem"));

  return (
    <section className="mt-6 space-y-3">
      <div role="group" aria-label="Chế độ" className="flex flex-wrap gap-2">
        {MODES.map((m) => (
          <button key={m.id} type="button" aria-pressed={m.id === mode.id} onClick={() => setView({ mode: m, view: m.views[0], request: request + 1 })} className={button}>
            {m.label}
          </button>
        ))}
      </div>
      <div role="group" aria-label={mode.id === "moc" ? "Mốc thời gian" : "Khu vực"} className="flex flex-wrap gap-2">
        {mode.id === "moc"
          ? MOCS.map((m) => (
              <button key={m.id} type="button" aria-pressed={m.id === moc.id} onClick={() => setMoc(m)} className={button}>
                {m.label}
              </button>
            ))
          : mode.views.map((v) => (
              <button key={v.id} type="button" aria-pressed={v.id === view.id} onClick={() => setView({ mode, view: v, request: request + 1 })} className={button}>
                {v.label}
              </button>
            ))}
      </div>
      <div className="flex flex-wrap gap-4 text-sm">
        {parts.map((p) => (
          <label key={p.id} className="flex items-center gap-2">
            <input type="checkbox" checked={!hidden.includes(p.id)} onChange={(e) => setHidden(e.target.checked ? hidden.filter((n) => n !== p.id) : [...hidden, p.id])} />{" "}
            {p.label}
          </label>
        ))}
      </div>
      <p aria-live="polite" className="rounded border border-vn-gold/50 px-3 py-2 text-sm">{mode.id === "moc" ? moc.caption : CAPTIONS[mode.id]}</p>
      <div role="img" aria-label={`Mô hình 3D: Khu di tích Minh Đạm, ${view.label.toLowerCase()}`} className="relative h-[65vh] w-full overflow-hidden rounded bg-[#b9c2cc]">
        <MinhDamScene view={view} request={request} mode={mode.id} moc={moc.id} hidden={hidden} />
      </div>
      <p className="text-xs text-vn-cream/60">Kéo để xoay, cuộn hoặc chụm hai ngón để phóng to, chuột phải hoặc hai ngón để di chuyển. Lần đầu tải khoảng 6 MB.</p>
    </section>
  );
}
