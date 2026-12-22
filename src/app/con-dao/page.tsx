import ConDaoViewer from "./ConDaoViewer";

export const metadata = { title: "Nhà tù Côn Đảo – mô hình 3D" };

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-5xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">Nhà tù Côn Đảo – mô hình 3D</h1>
      <p className="mt-2 text-sm text-vn-cream/70">
        Phục dựng minh họa một số khu của di tích, do chủ dự án tự dựng bằng Blender. Không phải bản quét hay bản vẽ đo đạc: kích thước, mặt đứng, cách chia phòng, cây cối và bố cục nghĩa trang có phần ước lượng hoặc minh họa; mộ không ghi tên. Sa bàn không phải bản đồ vị trí thật giữa các khu.
      </p>
      <ConDaoViewer />
      <p className="mt-4 text-xs text-vn-cream/60">
        Đường bao Trại 2 (Trại Phú Hải) và Cầu Tàu dựa trên © OpenStreetMap contributors (ODbL).
      </p>
    </main>
  );
}
