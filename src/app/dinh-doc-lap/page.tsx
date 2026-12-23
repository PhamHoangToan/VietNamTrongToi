import DinhViewer from "./DinhViewer";

export const metadata = { title: "Dinh Độc Lập – mô hình 3D" };

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-5xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">Dinh Độc Lập – mô hình 3D</h1>
      <p className="mt-2 text-sm text-vn-cream/70">
        Phục dựng minh họa dinh hiện nay (khánh thành ngày 31/10/1966, kiến trúc sư Ngô Viết Thụ) theo ảnh, do chủ dự án tự dựng bằng Blender, không phải bản vẽ khảo sát. Mặt sau và hai đầu hồi, hai hồ sen cạnh bậc thềm, trực thăng và cây cối phần lớn là ước lượng. Nội thất dựng đồ đạc theo ảnh, còn kích thước và vị trí phòng là giả định; phòng thông tin dưới hầm được giản lược. Phù điêu, tranh, thảm và bản đồ là vẽ phỏng.
      </p>
      <DinhViewer />
      <p className="mt-4 text-xs text-vn-cream/60">
        Mặt bằng tòa nhà dựa trên © OpenStreetMap contributors (ODbL).
      </p>
    </main>
  );
}
