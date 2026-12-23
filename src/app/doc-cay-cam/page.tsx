import DocCayCamViewer from "./DocCayCamViewer";

export const metadata = { title: "Di tích Dốc Cây Cám – mô hình 3D" };

const link = "underline hover:text-vn-gold";

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-5xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">Di tích Dốc Cây Cám, Đất Đỏ</h1>
      <p className="mt-2 text-sm text-vn-cream/70">
        Sa bàn minh họa do chủ dự án tự dựng bằng Blender theo ảnh, OpenStreetMap và dữ liệu độ cao SRTM, không phải số liệu đo đạc. Cao độ được phóng đại 2,5 lần để dễ quan sát con dốc. Kích thước cổng, nhà bia, sân là ước lượng; hoa văn giản lược; mặt sau bia để trống vì chưa có tư liệu.
      </p>
      <DocCayCamViewer />
      <p className="mt-4 text-xs text-vn-cream/60">
        Nguồn:{" "}
        <a href="https://www.baotangbrvt.org.vn/di-tich-doc-cay-cam/" target="_blank" rel="noopener noreferrer" className={link}>Bảo tàng Bà Rịa – Vũng Tàu – Di tích Dốc cây cám</a>
        {" · "}
        <a href="https://sunworld.vn/vi/vung-tau/cong-trinh-bieu-tuong/trai-nghiem-lich-su-hao-hung-tai-di-tich-doc-cay-cam-13913" target="_blank" rel="noopener noreferrer" className={link}>Ảnh bia và khuôn viên (Sun World)</a>
        {" · "}
        <a href="https://www.openstreetmap.org/node/1276315588" target="_blank" rel="noopener noreferrer" className={link}>© OpenStreetMap contributors</a>
      </p>
    </main>
  );
}
