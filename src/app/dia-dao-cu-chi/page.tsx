import CuChiViewer from "./CuChiViewer";

export const metadata = { title: "Địa đạo Củ Chi – mô hình 3D" };

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-5xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">Địa đạo Củ Chi – mô hình 3D cắt lớp</h1>
      <p className="mt-2 text-sm text-vn-cream/70">
        Sơ đồ minh họa theo ảnh, do chủ dự án tự dựng bằng Blender: không phải bản đồ khảo sát và không theo tỷ lệ. Theo Cục Di sản văn hóa, đường hầm có nhiều nhánh, có đoạn 2–3 tầng nối bằng nắp hầm, kèm lỗ thông hơi được ngụy trang. Độ sâu các tầng, kích thước hầm và buồng, đường ống thông hơi, cây cối và cách bày đồ đạc là ước lượng để hiển thị. Bến Dược và Bến Đình là hai bục trưng bày, công trình sắp xếp minh họa, không theo vị trí thật. Cảnh mặt đất là di tích hiện nay.
      </p>
      <CuChiViewer />
      <p className="mt-4 text-xs text-vn-cream/60">
        Nguồn:{" "}
        <a href="https://dsvh.gov.vn/di-tich-lich-su-dia-dao-cu-chi-1490" target="_blank" rel="noopener noreferrer" className="underline hover:text-vn-gold">
          Cục Di sản văn hóa – Di tích lịch sử Địa đạo Củ Chi
        </a>
      </p>
    </main>
  );
}
