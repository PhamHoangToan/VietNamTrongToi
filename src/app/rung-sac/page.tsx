import RungSacViewer from "./RungSacViewer";

export const metadata = { title: "Chiến khu Rừng Sác – mô hình 3D" };

const link = "underline hover:text-vn-gold";

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-5xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">Căn cứ Rừng Sác – sa bàn rừng ngập mặn 3D</h1>
      <p className="mt-2 text-sm text-vn-cream/70">
        Sa bàn minh họa do chủ dự án tự dựng bằng Blender: không phải bản đồ hay sơ đồ căn cứ; vị trí, số lượng và kích thước là ước lượng. Sạp cây trên cọc, bạt và máy diesel dựng theo ảnh quân đội Mỹ chụp ngày 27/10/1967 một kho dự trữ của quân giải phóng gần Rừng Sác (tư liệu NARA, phạm vi công cộng; chú thích ảnh không nói kho thuộc đơn vị nào, nên đây không phải bản vẽ căn cứ Đoàn 10); xuồng và trang phục theo ảnh đăng báo (chưa ghi rõ ảnh nào). Cầu thân chà là, hầm nổi, chưng cất nước ngọt và bồn hứng mưa chỉ dựng theo lời kể, chưa có ảnh. Cây và rễ theo hình thái cây ngập mặn ngày nay. Góc rừng trụi lá nhắc đến các đợt rải chất độc hóa học.
      </p>
      <RungSacViewer />
      <p className="mt-4 text-xs text-vn-cream/60">
        Nguồn:{" "}
        <a href="https://vov.vn/xa-hoi/phong-su/ky-i-anh-dung-kien-cuong-dac-cong-rung-sac-173575.vov" target="_blank" rel="noopener noreferrer" className={link}>VOV – Anh dũng kiên cường đặc công Rừng Sác</a>
        {" · "}
        <a href="https://quansuvn.net/index.php?topic=2542.0" target="_blank" rel="noopener noreferrer" className={link}>Hồi ký Lê Bá Ước, bản đăng lại trên diễn đàn quansuvn.net</a>
        {" · "}
        <a href="https://tuoitre.vn/tu-lieu-mat-ve-dac-cong-rung-sac-84537.htm" target="_blank" rel="noopener noreferrer" className={link}>Tuổi Trẻ – Tư liệu mật về đặc công Rừng Sác</a>
        {" · "}
        <a href="https://commons.wikimedia.org/wiki/File:Company_B,_3rd_Battalion,_60th_Infantrymen_examine_a_diesel_engine_found_with_a_VC_supply_cache_in_the_Rung_Sat_Special_Zone.jpg" target="_blank" rel="noopener noreferrer" className={link}>Wikimedia Commons – ảnh NARA 111-CCV-586B-SC661928 (27/10/1967)</a>
      </p>
    </main>
  );
}
