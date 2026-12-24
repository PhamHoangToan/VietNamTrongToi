import NhaThoViewer from "./NhaThoViewer";

export const metadata = { title: "Nhà thờ Đức Bà Sài Gòn – mô hình 3D" };

const link = "underline hover:text-vn-gold";
const commons = (file: string) => `https://commons.wikimedia.org/wiki/File:${encodeURIComponent(file.replaceAll(" ", "_"))}`;
const SOURCES = [
  ["Cổng du lịch TP.HCM – Nhà thờ Đức Bà", "https://hello.hochiminhcity.gov.vn/en/discover/nha-tho-duc-ba"],
  ["© OpenStreetMap contributors", "https://www.openstreetmap.org/way/801950766"],
];
// ảnh chụp kính đã cắt làm vân trong mô hình: giấy phép CC buộc ghi công
const PHOTOS = [
  ["Cửa kính.jpg", "Ngô Trung", "CC BY-SA 3.0"],
  ["Nhà Thờ Đức Bà Sài Gòn 002.jpg", "pham xuan nghi", "CC BY 2.0"],
];

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-5xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">Vương cung thánh đường Đức Bà Sài Gòn</h1>
      <p className="mt-2 text-sm text-vn-cream/70">
        Xây từ năm 1877 đến 1880 theo đồ án của kiến trúc sư J. Bourard. Mô hình minh họa do chủ dự án tự dựng bằng Blender theo ảnh và OpenStreetMap, không
        phải số liệu đo đạc. Số nhịp, chiều cao các tầng, tượng, đồ thờ và cây cối là ước lượng; phần lớn kính màu là hoa văn minh họa, chỉ ba ô chép từ ảnh
        và vị trí của chúng trong mô hình là đặt tạm. Công trình đang được trùng tu; mô hình không thể hiện giàn giáo, hai thánh giá vàng theo diện mạo năm 2026.
      </p>
      <NhaThoViewer />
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
        Ảnh Wikimedia Commons đã cắt, đổi cỡ làm vân kính (phần dẫn xuất từ ảnh CC BY-SA giữ cùng giấy phép):{" "}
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
