"use client";
import Link from "next/link";
import { useEffect } from "react";
import { useMapStore } from "@/store/useMapStore";
import { allLocations, categoryLabel, getLocation, hasPin, regionLabel } from "@/lib/locations";
import { isConfirmed, statusLabelVi } from "@/lib/verification";

const SA_BAN_INFO: Record<string, { note: string; href: string; link: string }> = {
  "con-dao": {
    note: "Sa bàn 3D đang hiện phủ lên đảo trên bản đồ: phục dựng minh họa, không phải bản đồ vị trí thật.",
    href: "/con-dao",
    link: "Xem Trại 2, chuồng cọp, Cầu Tàu, Hàng Dương",
  },
  "ben-nha-rong": {
    note: "Đang hiện mô hình Bảo tàng ngày nay: phục dựng minh họa, phóng to nhiều lần so với bản đồ.",
    href: "/ben-nha-rong",
    link: "Xem Bến Nhà Rồng năm 1911",
  },
  "dinh-doc-lap": {
    note: "Đang hiện mô hình Dinh và sân trước: phục dựng minh họa, phóng to nhiều lần so với bản đồ.",
    href: "/dinh-doc-lap",
    link: "Xem khuôn viên và nội thất Dinh",
  },
  "cu-chi": {
    note: "Đang hiện khối cắt lớp địa đạo: sơ đồ minh họa, không phải bản đồ đường hầm, phóng to nhiều lần so với bản đồ.",
    href: "/dia-dao-cu-chi",
    link: "Xem các tầng hầm, Bến Dược, Bến Đình",
  },
  "rung-sac": {
    note: "Đang hiện sa bàn rừng ngập mặn: minh họa, không phải sơ đồ căn cứ, phóng to nhiều lần so với bản đồ.",
    href: "/rung-sac",
    link: "Xem sạp, xuồng và kênh rạch",
  },
  "doc-cay-cam": {
    note: "Đang hiện sa bàn khu di tích bên quốc lộ 55: minh họa, cao độ và tỷ lệ đã phóng đại.",
    href: "/doc-cay-cam",
    link: "Xem con dốc, khu bia, năm 1947 và 1954",
  },
  "minh-dam": {
    note: "Đang hiện sa bàn phần nam dãy Minh Đạm: minh họa, cao độ phóng đại, không phải ranh giới di tích.",
    href: "/minh-dam",
    link: "Xem núi, hang đá, đền liệt sĩ và căn cứ minh họa",
  },
  "lang-ong-ba-chieu": {
    note: "Đang hiện mô hình khu lăng: minh họa, không phải số liệu đo đạc, phóng to nhiều lần so với bản đồ.",
    href: "/lang-ong",
    link: "Xem tam quan, khu mộ, miếu thờ và lễ Khai hạ",
  },
  "buu-dien-thanh-pho": {
    note: "Đang hiện mô hình Bưu điện: dựng minh họa, phóng to nhiều lần so với bản đồ.",
    href: "/buu-dien",
    link: "Xem đồng hồ, sảnh vòm và bản đồ cổ",
  },
  "nha-tho-duc-ba": {
    note: "Đang hiện mô hình nhà thờ: minh họa, không phải số liệu đo đạc, phóng to nhiều lần so với bản đồ.",
    href: "/nha-tho-duc-ba",
    link: "Xem tháp chuông, mặt tiền và nội thất",
  },
  "nha-luu-niem-vo-thi-sau": {
    note: "Đang hiện sa bàn khu lưu niệm: phục dựng minh họa, phóng to nhiều lần so với bản đồ.",
    href: "/vo-thi-sau",
    link: "Xem nhà lưu niệm, tượng đài và đền thờ",
  },
};

// Danh sách địa danh (cũng là cách truy cập bằng bàn phím/trình đọc màn hình) và bảng thông tin.
export default function LocationPanel() {
  const hoveredId = useMapStore((s) => s.hoveredId);
  const selectedId = useMapStore((s) => s.selectedId);
  const saBanHidden = useMapStore((s) => s.saBanHidden);
  const { setSelected, setHovered } = useMapStore.getState();
  const loc = getLocation(selectedId);
  const hovered = getLocation(hoveredId);
  const cluster = useMapStore((s) => s.cluster);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      useMapStore.getState().setCluster(null);
      setSelected(null);
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [setSelected]);

  return (
    <>
      <nav aria-label="Danh sách địa danh" className="absolute inset-x-3 top-24 z-10 rounded bg-vn-deep/85 p-2 text-sm backdrop-blur md:inset-x-auto md:left-3 md:top-20 md:w-52">
        <h2 className="px-2 pb-1 text-xs font-bold uppercase tracking-wide text-vn-gold">Địa danh</h2>
        <ul className="flex gap-1 overflow-x-auto md:block">
          {allLocations.map((l) => {
            const pin = hasPin(l);
            const hasInfo = !!l.description && isConfirmed(l.status);
            return (
              <li key={l.id}>
                <button
                  type="button"
                  disabled={!pin && !hasInfo}
                  onClick={() => setSelected(l.id)}
                  onMouseEnter={() => pin && setHovered(l.id)}
                  onMouseLeave={() => setHovered(null)}
                  aria-current={selectedId === l.id}
                  
                  className={`w-full whitespace-nowrap rounded px-2 py-1.5 text-left md:whitespace-normal hover:bg-vn-cream/10 disabled:cursor-not-allowed disabled:text-vn-cream/40 ${selectedId === l.id ? "bg-vn-cream/15 text-vn-gold" : ""}`}
                >
                  {l.titleVi}
                  {!pin && <span className="block text-[11px] text-vn-cream/60">không có pin (tọa độ chưa xác minh)</span>}
                </button>
              </li>
            );
          })}
        </ul>
        <p className="mt-2 hidden border-t border-vn-cream/20 pt-2 text-[11px] leading-snug text-vn-cream/60 md:block">
          Kéo để xoay · giữ Shift (hoặc chuột phải) rồi kéo để di chuyển · cuộn để phóng to
        </p>
      </nav>

      {cluster && (
        <ul
          aria-label="Chọn địa danh trong cụm"
          style={{ left: Math.max(8, cluster.x - 100), top: cluster.y + 12 }}
          className="absolute z-30 w-52 rounded bg-vn-deep p-1 text-sm shadow-lg"
        >
          {cluster.ids.map((id) => (
            <li key={id}>
              <button type="button" onClick={() => setSelected(id)} className="w-full rounded px-2 py-2 text-left hover:bg-vn-cream/10">
                {getLocation(id)?.titleVi}
              </button>
            </li>
          ))}
          <li>
            <button type="button" onClick={() => useMapStore.getState().setCluster(null)} className="w-full rounded px-2 py-1 text-left text-xs text-vn-cream/60 hover:bg-vn-cream/10">
              Đóng
            </button>
          </li>
        </ul>
      )}

      {hovered && !loc && (
        <p role="status" className="pointer-events-none absolute left-1/2 top-60 md:top-20 z-10 -translate-x-1/2 rounded bg-vn-deep/90 px-3 py-1.5 text-sm font-medium text-vn-cream">
          {hovered.titleVi}
        </p>
      )}

      {loc && (
        <aside
          aria-label={`Thông tin: ${loc.titleVi}`}
          className="absolute inset-x-0 bottom-0 z-20 max-h-[45vh] overflow-y-auto rounded-t bg-vn-deep p-5 text-vn-cream md:inset-x-auto md:bottom-auto md:right-4 md:top-20 md:max-h-[calc(100vh-7rem)] md:w-96 md:rounded"
        >
          <div className="flex items-start justify-between gap-3">
            <h2 className="text-xl font-bold text-vn-gold">{loc.titleVi}</h2>
            <button type="button" onClick={() => setSelected(null)} className="rounded border border-vn-cream/40 px-2 py-0.5 text-sm hover:bg-vn-cream/10">
              Đóng
            </button>
          </div>
          <p className="mt-1 text-sm text-vn-cream/80">
            {categoryLabel[loc.category]} · {regionLabel[loc.region]}
          </p>

          <p className="mt-4 text-sm leading-relaxed text-vn-cream/90">
            {loc.description && isConfirmed(loc.status) ? loc.description : "Chưa có nội dung mô tả được kiểm chứng."}
          </p>
          {SA_BAN_INFO[loc.id] && (
            <div className="mt-3">
              {saBanHidden ? (
                <button type="button" onClick={() => useMapStore.getState().setSaBanHidden(false)} className="rounded border border-vn-cream/40 px-3 py-1.5 text-sm hover:bg-vn-cream/10">
                  Hiện lại sa bàn 3D trên bản đồ
                </button>
              ) : (
                <p className="text-xs text-vn-cream/60">{SA_BAN_INFO[loc.id].note} Bấm ✕ dưới bản đồ để tắt.</p>
              )}
              <Link href={SA_BAN_INFO[loc.id].href} className="mt-2 inline-block rounded border border-vn-gold px-3 py-1.5 text-sm text-vn-gold hover:bg-vn-cream/10">
                {SA_BAN_INFO[loc.id].link}
              </Link>
            </div>
          )}
          {loc.significance && isConfirmed(loc.status) && (
            <section className="mt-3 text-sm">
              <h3 className="font-bold">Ý nghĩa, xếp hạng</h3>
              <p className="leading-relaxed text-vn-cream/90">{loc.significance}</p>
            </section>
          )}
          {loc.contentNotes && loc.contentNotes.length > 0 && (
            <section className="mt-3 rounded bg-vn-cream/10 p-2 text-xs text-vn-cream/80">
              <h3 className="font-bold">Lưu ý về dữ liệu</h3>
              <ul className="list-disc pl-4">
                {loc.contentNotes.map((n) => (
                  <li key={n}>{n}</li>
                ))}
              </ul>
            </section>
          )}

          {loc.coordinates && (
            <section className="mt-4 text-sm">
              <h3 className="font-bold">Tọa độ</h3>
              {isConfirmed(loc.coordinatesStatus) ? (
                <p>
                  {loc.coordinates.lat.toFixed(4)}°B, {loc.coordinates.lng.toFixed(4)}°Đ
                </p>
              ) : (
                <p>Chưa có tọa độ được xác minh nên không hiển thị.</p>
              )}
              <p className="text-vn-cream/70">Trạng thái: {statusLabelVi[loc.coordinatesStatus]}</p>
              {loc.coordinateCheck && (
                <p className="mt-1 text-xs text-vn-cream/60">
                  Các nguồn lệch tối đa {loc.coordinateCheck.maxDistanceKm} km. {loc.coordinateCheck.note}
                  {!loc.coordinateCheck.officialSourceRead && " Chưa đối chiếu nguồn chính thức (UNESCO, Cục Di sản)."}
                </p>
              )}
            </section>
          )}

          <section className="mt-4 text-sm">
            <h3 className="font-bold">Nguồn nội dung</h3>
            <ul className="mt-1 list-disc pl-5">
              {loc.sources.map((s) => (
                <li key={s.url}>
                  <a href={s.url} target="_blank" rel="noopener noreferrer" className="underline hover:text-vn-gold">
                    {s.name}
                  </a>
                </li>
              ))}
            </ul>
            <h3 className="mt-3 font-bold">Nguồn tọa độ</h3>
            <ul className="mt-1 list-disc pl-5">
              {loc.coordinateSources.map((s) => (
                <li key={s.url}>
                  <a href={s.url} target="_blank" rel="noopener noreferrer" className="underline hover:text-vn-gold">
                    {s.name}
                  </a>
                </li>
              ))}
            </ul>
          </section>
        </aside>
      )}
    </>
  );
}
