import LangOngViewer from "./LangOngViewer";

export const metadata = { title: "Lăng Ông Bà Chiểu – mô hình 3D" };

const link = "underline hover:text-vn-gold";
const commons = (file: string) => `https://commons.wikimedia.org/wiki/File:${encodeURIComponent(file.replaceAll(" ", "_"))}`;
const SOURCES = [
  ["Sở VHTT TP.HCM – Danh sách di tích đã xếp hạng", "https://svhtt.hochiminhcity.gov.vn/tin-chi-tiet/-/chi-tiet/danh-sach-cac-cong-trinh-%C4%91ia-%C4%91iem-%C4%91a-%C4%91uoc-quyet-%C4%91inh-xep-hang-di-tich-tren-%C4%91ia-ban-thanh-pho-ho-chi-minh-%C4%91en-ngay-20-4-2016--20935-1.html"],
  ["Báo Sài Gòn Giải Phóng – Lăng Ông Bà Chiểu: chứng nhân lịch sử", "https://www.sggp.org.vn/lang-ong-ba-chieu-chung-nhan-lich-su-vung-dat-sai-gon-gia-dinh-xua-post501300.html"],
  ["© OpenStreetMap contributors", "https://www.openstreetmap.org/?mlat=10.8018318&mlon=106.6970008#map=18/10.8018318/106.6970008"],
];
// ảnh đã cắt làm vân bề mặt trong mô hình: giấy phép CC buộc ghi công
const PHOTOS = [
  ["Bàn thờ Lê Chất.jpg", "Bùi Thụy Đào Nguyên", "CC BY-SA 3.0"],
  ["Lang ong Ba Chieu Binh Thanh - panoramio (7).jpg", "trungydang", "CC BY 3.0"],
  ["Nhà bia trong khu Lăng Ông Bà Chiểu.jpg", "Bùi Thụy Đào Nguyên", "CC BY-SA 3.0"],
  ["Nội dung bia trong khu Lăng Ông Bà Chiểu.jpg", "Tokeisan", "phạm vi công cộng"],
];

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-5xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">Lăng Ông Bà Chiểu (Thượng Công Miếu)</h1>
      <p className="mt-2 text-sm text-vn-cream/70">
        Mô hình minh họa do chủ dự án tự dựng bằng Blender theo ảnh và OpenStreetMap, không phải số liệu đo đạc. Kích thước, độ cao, cây cối, cổng phụ và
        vị trí đồ thờ là ước lượng; tượng, phù điêu và hình thêu được giản lược.
      </p>
      <LangOngViewer />
      <p className="mt-4 text-xs text-vn-cream/60">
        Nguồn:{" "}
        {SOURCES.map(([name, url], i) => (
          <span key={url}>
            {i > 0 && " · "}
            <a href={url} target="_blank" rel="noopener noreferrer" className={link}>{name}</a>
          </span>
        ))}
      </p>
      <p className="mt-2 text-xs text-vn-cream/60">
        Ảnh Wikimedia Commons đã cắt, đổi cỡ làm vân bề mặt (phần dẫn xuất từ ảnh CC BY-SA giữ cùng giấy phép):{" "}
        {PHOTOS.map(([file, author, license], i) => (
          <span key={file}>
            {i > 0 && " · "}
            <a href={commons(file)} target="_blank" rel="noopener noreferrer" className={link}>{file}</a> – {author}, {license}
          </span>
        ))}
      </p>
    </main>
  );
}
