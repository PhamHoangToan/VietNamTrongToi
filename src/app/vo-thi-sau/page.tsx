import VoThiSauViewer from "./VoThiSauViewer";

export const metadata = { title: "Khu lưu niệm Võ Thị Sáu – mô hình 3D" };

const link = "underline hover:text-vn-gold";

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-5xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">Khu lưu niệm nữ Anh hùng liệt sĩ Võ Thị Sáu, Đất Đỏ</h1>
      <p className="mt-2 text-sm text-vn-cream/70">
        Phục dựng minh họa do chủ dự án tự dựng bằng Blender theo ảnh báo chí, không phải số liệu đo đạc. Khoảng cách giữa nhà lưu niệm và công viên tượng đài đã được rút ngắn (thực tế khoảng 150 m). Tượng và phù điêu giản lược, không phải bản sao tác phẩm của nhà điêu khắc Trần Thanh Thanh. Mặt sau các công trình, phần lớn nội thất, vị trí cây, nhà phụ và cổng là minh họa; khung ảnh trưng bày để trống. Phần mộ chị ở Nghĩa trang Hàng Dương, Côn Đảo.
      </p>
      <VoThiSauViewer />
      <p className="mt-4 text-xs text-vn-cream/60">
        Nguồn:{" "}
        <a href="https://daidoanket.vn/khanh-thanh-cong-vien-tuong-dai-nha-luu-niem-nu-anh-hung-liet-sy-vo-thi-sau-10304581.html" target="_blank" rel="noopener noreferrer" className={link}>Báo Đại Đoàn Kết</a>
        {" · "}
        <a href="https://vov.vn/xa-hoi/khanh-thanh-du-an-cong-vien-tuong-dai-nha-luu-niem-anh-hung-liet-sy-vo-thi-sau-post1194990.vov" target="_blank" rel="noopener noreferrer" className={link}>VOV – Khánh thành dự án công viên tượng đài, nhà lưu niệm</a>
        {" · "}
        <a href="https://tuoitre.vn/dulichtphcm/tim-ve-que-huong-nu-anh-hung-huyen-thoai-vo-thi-sau-10714530.htm" target="_blank" rel="noopener noreferrer" className={link}>Tuổi Trẻ – Tìm về quê hương nữ anh hùng Võ Thị Sáu</a>
        {" · "}
        <a href="https://www.openstreetmap.org/way/569352552" target="_blank" rel="noopener noreferrer" className={link}>© OpenStreetMap contributors</a>
      </p>
    </main>
  );
}
