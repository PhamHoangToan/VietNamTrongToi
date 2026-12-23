import MinhDamViewer from "./MinhDamViewer";

export const metadata = { title: "Khu di tích Minh Đạm – mô hình 3D" };

const link = "underline hover:text-vn-gold";
const SOURCES = [
  ["VietNamNet 2013 – Visiting the historic guerilla base of Minh Dam", "https://vietnamnet.vn/en/visiting-the-historic-guerilla-base-of-minh-dam-E79668.html"],
  ["VietNamNet 2026 – Căn cứ trên núi Minh Đạm", "https://vietnamnet.vn/can-cu-bi-mat-it-nguoi-biet-tren-ngon-nui-mang-ten-2-nha-cach-mang-o-tphcm-2511023.html"],
  ["Báo ảnh Việt Nam – Trở về chiến khu Minh Đạm", "https://vietnam.vnanet.vn/vietnamese/tin-tuc/tro-ve-chien-khu-minh-dam-tp-ho-chi-minh-414510.html"],
  ["© OpenStreetMap contributors", "https://www.openstreetmap.org/node/2653846762"],
];

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-5xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">Khu di tích lịch sử Minh Đạm</h1>
      <p className="mt-2 text-sm text-vn-cream/70">
        Sa bàn minh họa do chủ dự án tự dựng bằng Blender theo ảnh, OpenStreetMap và độ cao SRTM 30 m, không phải số liệu đo đạc. Địa hình chi tiết, hình
        dạng đá và phần khuất trong hang là tái dựng nghệ thuật; kích thước công trình là ước lượng. Chưa tìm được ảnh tư liệu thời kháng chiến. Về mốc
        treo cờ, trang theo VietNamNet (tháng 7/1933); một số nguồn khác ghi năm 1931.
      </p>
      <MinhDamViewer />
      <p className="mt-4 text-xs text-vn-cream/60">
        Nguồn:{" "}
        {SOURCES.map(([name, url], i) => (
          <span key={url}>
            {i > 0 && " · "}
            <a href={url} target="_blank" rel="noopener noreferrer" className={link}>{name}</a>
          </span>
        ))}
      </p>
    </main>
  );
}
