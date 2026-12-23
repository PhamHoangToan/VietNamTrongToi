import RungSacViewer from "./RungSacViewer";

export const metadata = { title: "Chiến khu Rừng Sác – mô hình 3D" };

const link = "underline hover:text-vn-gold";

export default function Page() {
  return (
    <main className="mx-auto w-full max-w-5xl flex-1 px-6 pt-24 pb-12">
      <h1 className="text-3xl font-bold text-vn-gold">Căn cứ Rừng Sác – sa bàn rừng ngập mặn 3D</h1>
      <p className="mt-2 text-sm text-vn-cream/70">
        Sa bàn minh họa do chủ dự án tự dựng bằng Blender: không phải bản đồ hay sơ đồ căn cứ; vị trí, số lượng và kích thước là ước lượng. Sạp cây trên cọc, bạt, hòm và máy diesel dựng theo ảnh chụp tại Rừng Sác ngày 27/10/1967; xuồng và trang phục theo ảnh đăng báo. Cầu thân chà là, hầm nổi, chưng cất nước ngọt và bồn hứng mưa chỉ dựng theo lời kể, chưa có ảnh. Cây và rễ theo hình thái cây ngập mặn ngày nay. Góc rừng trụi lá nhắc đến các đợt rải chất độc hóa học.
      </p>
      <RungSacViewer />
      <p className="mt-4 text-xs text-vn-cream/60">
        Nguồn:{" "}
        <a href="https://vov.vn/xa-hoi/phong-su/ky-i-anh-dung-kien-cuong-dac-cong-rung-sac-173575.vov" target="_blank" rel="noopener noreferrer" className={link}>VOV – Anh dũng kiên cường đặc công Rừng Sác</a>
        {" · "}
        <a href="https://quansuvn.net/index.php?topic=2542.0" target="_blank" rel="noopener noreferrer" className={link}>Hồi ký Lê Bá Ước (quansuvn.net)</a>
        {" · "}
        <a href="https://tuoitre.vn/tu-lieu-mat-ve-dac-cong-rung-sac-84537.htm" target="_blank" rel="noopener noreferrer" className={link}>Tuổi Trẻ – Tư liệu mật về đặc công Rừng Sác</a>
        {" · "}
        <a href="https://commons.wikimedia.org/w/index.php?search=%22Rung+Sat%22+%22Company+B%22" target="_blank" rel="noopener noreferrer" className={link}>Wikimedia Commons – ảnh Rừng Sác 1967</a>
      </p>
    </main>
  );
}
