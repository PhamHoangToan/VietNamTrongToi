import BuuDienViewer from "./BuuDienViewer";

export const metadata = { title: "Bưu điện Trung tâm Sài Gòn – mô hình 3D" };

const link = "underline hover:text-vn-gold";
const commons = (file: string) => `https://commons.wikimedia.org/wiki/File:${encodeURIComponent(file.replaceAll(" ", "_"))}`;
const SOURCES = [
  ["Cổng du lịch TP.HCM – Bưu điện Thành phố", "https://hello.hochiminhcity.gov.vn/en/discover/buu-dien-thanh-pho"],
  ["© OpenStreetMap contributors", "https://www.openstreetmap.org/way/39514793"],
];
// ảnh dùng trong mô hình: giấy phép CC buộc ghi công
const PHOTOS = [
  ["Saigon et ses environs (1892), Saigon Central Post Office.JPG", "Prenn", "CC BY-SA 3.0"],
  ["Map of telegraph lines - Saigon Central Post Office - Ho Chi Minh City, Vietnam - DSC01156.JPG", "Daderot", "CC0"],
  ["Saigon Central Post Office Lobby.jpg", "WiNG", "CC BY 3.0"],
];

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-5xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">Bưu điện Trung tâm Sài Gòn</h1>
      <p className="mt-2 text-sm text-vn-cream/70">
        Xây khoảng năm 1886–1891, ở số 2 Công xã Paris, đối diện Nhà thờ Đức Bà; đến nay vẫn là bưu điện. Mô hình minh họa do chủ dự án tự dựng bằng Blender
        theo ảnh và OpenStreetMap, không phải số liệu đo đạc. Phù điêu được giản lược; số nhịp sảnh, chiều cao trong nhà, cây, đèn là ước lượng; mái và mặt sau
        là phỏng đoán; chưa xác minh bản đồ nào treo bên trái, bản nào bên phải. Nhà thờ Đức Bà phía đối diện chỉ dựng khối đơn giản.
      </p>
      <BuuDienViewer />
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
        Ảnh Wikimedia Commons đã cắt, đổi cỡ để làm bản đồ và chân dung trong mô hình (phần dẫn xuất từ ảnh CC BY-SA giữ cùng giấy phép):{" "}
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
