import { assetRecords, dataSources } from "@/lib/registry";
import { isConfirmed, statusLabelVi } from "@/lib/verification";
import type { RegistryRecord } from "@/types/data";

export const metadata = { title: "Ghi công và nguồn" };

function Records({ list }: { list: RegistryRecord[] }) {
  return (
    <ul className="mt-4 space-y-3">
      {list.map((r) => (
        <li key={r.id} className="rounded bg-vn-deep/70 p-4 text-base">
          <div className="flex flex-wrap items-baseline justify-between gap-2">
            <h3 className="text-base font-bold">{r.dataType}</h3>
            <span className={isConfirmed(r.status) ? "text-vn-gold" : "text-vn-cream/90"}>
              {statusLabelVi[r.status]}
            </span>
          </div>
          <dl className="mt-2 grid grid-cols-[7rem_1fr] gap-x-3 gap-y-1">
            <dt className="text-vn-cream/90">Nguồn</dt>
            <dd>
              {r.sourceUrl ? (
                <a href={r.sourceUrl} target="_blank" rel="noopener noreferrer" className="underline hover:text-vn-gold">
                  {r.sourceName}
                </a>
              ) : (
                r.sourceName
              )}
            </dd>
            <dt className="text-vn-cream/90">Giấy phép</dt>
            <dd>{r.license ?? "Chưa xác định"}</dd>
            <dt className="text-vn-cream/90">Kiểm tra lần cuối</dt>
            <dd>{r.lastChecked ?? "Chưa kiểm tra"}</dd>
            <dt className="text-vn-cream/90">Ghi chú</dt>
            <dd>{r.usageNotes}</dd>
          </dl>
        </li>
      ))}
    </ul>
  );
}

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-3xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">Ghi công và nguồn</h1>
      <p className="mt-2 text-base text-vn-cream/90">
        Mọi dữ liệu và tài nguyên của dự án đều có một bản ghi nguồn, giấy phép và trạng thái xác minh. Mục chưa xác
        minh hoặc chưa có được ghi rõ, không trình bày như sự thật.
      </p>

      <section className="mt-6 rounded border border-vn-gold/40 p-4 text-base">
        <h2 className="font-bold text-vn-gold">Lưu ý về bản đồ</h2>
        <ul className="mt-2 list-disc space-y-1 pl-5">
          <li>Đường viền đất liền là ranh giới hành chính, không phải ranh giới chủ quyền trên biển.</li>
          <li>Bản đồ chỉ thể hiện TP. Hồ Chí Minh sau hợp nhất năm 2025 (168 đơn vị cấp xã, gồm đặc khu Côn Đảo); không thể hiện các vùng khác của cả nước.</li>
          <li>Diện tích theo bộ ranh giới HDX là 6.746,9 km², báo chí ghi khoảng 6.772 km²; chưa giải thích được chênh lệch khoảng 0,4%.</li>
          <li>Bộ dữ liệu không phân biệt phường, xã, đặc khu và không cho biết đơn vị thuộc tỉnh cũ nào; trang không suy đoán.</li>
          <li>Độ cao đã được làm trơn và phóng đại nên chỉ mang tính minh họa.</li>
        </ul>
      </section>

      <section className="mt-4 rounded border border-vn-cream/30 p-4 text-base">
        <h2 className="font-bold text-vn-gold">Ghi công bắt buộc</h2>
        <ul className="mt-2 list-disc space-y-1 pl-5">
          <li>
            Địa hình: produced using Copernicus WorldDEM-90 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH
            2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
          </li>
          <li>Ranh giới TP. Hồ Chí Minh: HDX, giấy phép CC BY-IGO.</li>
          <li>Tọa độ địa danh có đối chiếu với © OpenStreetMap contributors (ODbL) và Wikidata (CC0).</li>
        </ul>
      </section>

      <h2 className="mt-10 text-2xl font-bold text-vn-gold">Nguồn dữ liệu</h2>
      <Records list={dataSources} />

      <h2 className="mt-10 text-2xl font-bold text-vn-gold">Tài nguyên (hình ảnh, mô hình, âm thanh)</h2>
      <Records list={assetRecords} />
    </main>
  );
}
