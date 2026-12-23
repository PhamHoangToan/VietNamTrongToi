import NhaRongViewer from "./NhaRongViewer";

export const metadata = { title: "Bến Nhà Rồng – mô hình 3D" };

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-5xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">Bến Nhà Rồng – mô hình 3D</h1>
      <p className="mt-2 text-sm text-vn-cream/70">
        Phục dựng minh họa theo ảnh, do chủ dự án tự dựng bằng Blender, không phải bản vẽ khảo sát: mọi cao độ và độ dốc mái là ước lượng, mặt sau là tái dựng nghệ thuật. Bản năm 1911 dựa trên bưu ảnh đầu thế kỷ 20 (không ảnh nào chắc chắn chụp đúng năm 1911): màu sơn và ngói, chi tiết rồng, mào nóc, cửa, lan can, rèm và sân vườn là tái dựng nghệ thuật. Bản ngày nay theo ảnh chụp trước đợt cải tạo năm 2026. Tượng Nguyễn Tất Thành giữa sân (điêu khắc gia Phạm Mười, khánh thành 5/6/2003, cao 3,3 m theo báo chí, chưa đối chiếu với Bảo tàng) được diễn họa theo ảnh chính diện; khuôn mặt và mặt sau không phải bản sao chính xác. Chưa dựng tàu Amiral Latouche Tréville.
      </p>
      <NhaRongViewer />
      <p className="mt-4 text-xs text-vn-cream/60">
        Mặt bằng tòa nhà dựa trên © OpenStreetMap contributors (ODbL).
      </p>
    </main>
  );
}
