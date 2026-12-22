# ART-05 – Phân tích ảnh tham chiếu (Giai đoạn 1, chờ duyệt)

Ảnh: `_tong_hop_hue.jpg`, `_tong_hop_ngua_1.jpg`, `_tong_hop_ngua_2.jpg`; ảnh gốc trong `hue/`, `ngua/`.
Ảnh thuộc bản quyền của các báo/trang nguồn: chỉ dùng để tham chiếu, không đưa lên web, không cắt làm texture.

## Ảnh then chốt
| Ảnh | Cho thấy |
|---|---|
| ngua/vtc_29-13192479.jpg | Chụp bạc/đồng, dáng nghiêng, mặt trong |
| ngua/tt4.jpg | Mặt trong: lưới sườn mịn, vành, thêu rồng, đĩa đỉnh |
| ngua/tt2.jpg | Lớp mê sườn khi chưa lợp lá |
| ngua/bvh2.jpg | Quai vải đen, đầu quai tím; mép vành |
| hue/kp2.jpg | Nhìn xuyên sáng: các vòng vành và chồng lớp lá |
| hue/tg1.jpg | Họa tiết sen giữa hai lớp lá, vành đồng tâm |
| hue/wm_making.jpg, hue/vh*.* | Khung chằm (khuôn), xếp lá |

## Khác biệt
| Bộ phận | Nón lá Huế | Nón ngựa Phú Gia |
|---|---|---|
| Sườn | 16 vòng vành mảnh, không có nan dọc (thanh đen trong ảnh là khuôn chằm) | Mê sườn đan nan giang rất mịn (dọc + xiên + vòng), vài vành lớn |
| Lá | 2 lớp lá mỏng, xuyên sáng, họa tiết kẹp giữa | Lá kè chẻ sợi mảnh, phủ kín mặt ngoài |
| Trang trí | Nón bài thơ: hình cắt, chỉ thấy khi soi sáng | Thêu màu trên sườn, thấy ở mặt trong |
| Đỉnh | Chóp nhọn bằng lá | Chụp kim loại chạm long, phụng, chữ Thọ/Phúc, viền răng sò, núm nhọn |
| Vành ngoài | Mảnh | Dày, quấn viền |
| Quai | Lụa mềm | Vải bản rộng (ảnh: đen, đầu tím) |

## Tỷ lệ dự kiến (ước lượng từ ảnh, chưa đo hiện vật)
- Huế: Ø 41 cm, cao 19 cm, 16 vành, lá dày ~0,3 mm (dựng ~0,6 mm mỗi lớp).
- Ngựa: Ø 44 cm, cao thân 19–20 cm; chụp Ø ≈ 0,39 Ø nón; núm ~3 cm.

## Cấu trúc mesh
Biên dạng là đường cong lấy điểm từ ảnh, xoay tròn thành mesh bằng bpy (không dùng primitive cone).

Huế: `LaTrong`, `HoaTiet` (lớp giữa), `LaNgoai` (các mảng lá chồng mép, solidify), `Vanh_01..16` (curve), `VanhNgoai`, `Chi` (mũi khâu), `Chop`, `Quai`, `NutQuai`.

Ngựa: `MeSuon` (lưới nan), `VanhLon`, `VanhNgoai`, `ThanLa`, `Theu_*` (mỗi họa tiết một mesh riêng), `DiaDinh`, `ChupBac`, `Num`, `VienChiVanh`, `Quai`.

## Phương án chi tiết
| Phương án | Được | Mất |
|---|---|---|
| Toàn hình học | Cận cảnh đẹp nhất | Quá nặng cho web |
| Toàn texture | Rất nhẹ | Phẳng, giống nhựa khi zoom |
| **Lai (đề xuất)** | Vành, mép, mũi khâu, chụp, quai là hình học; gân lá, lưới mịn, chạm nổi, thêu dùng texture + normal map | Zoom rất sát sẽ thấy lưới là ảnh |

Texture sinh bằng script, lưu PNG, nhúng vào GLB (node procedural của Blender không xuất được sang GLB).
Mục tiêu: Huế ≤ 80k tris, ngựa ≤ 150k tris, mỗi GLB ≤ 8 MB.
Xuyên sáng: GLB không tái hiện tốt; web cần bật/tắt lớp `HoaTiet` để giả lập "soi nắng".

## Chưa đủ căn cứ
- Kích thước thật của cả hai mẫu.
- Số vành nón ngựa: nguồn ghi 10 lớp, 12 vành, 3 lớp mê sườn. Sẽ dựng theo số vành nhìn thấy trong tt4/vtc_29.
- Quai nón ngựa: ảnh là vải đen, bài viết nói lụa đỏ/xanh có tua.
- Quai nón Huế và điểm buộc bên trong: chưa có ảnh cận cảnh.
- Chữ thêu đỏ mặt trong nón ngựa: không đọc chắc được.
- Cấu tạo mặt dưới chụp bạc và cách gắn.

## Nguồn
- https://tuoitre.vn/nld/thoi-su/doc-dao-non-ngua-phu-gia-dat-vo-binh-dinh-2020011913461798.htm
- https://baovanhoa.vn/doi-song/hanh-trinh-tu-di-san-van-hoa-den-diem-den-trai-nghiem-193474.html
- https://vtcnews.vn/non-ngua-phu-gia-gan-300-tuoi-ar880329.html
- https://visithue.vn/ky-cong-lam-non-bai-tho/?pid=MjMyMzR8Y3NkbGRs0
- https://khamphahue.com.vn/desktopmodules/DNNTinBai/PrintTinBai.aspx?newsid=2BE0201C-937C-4DFC-BA77-AC1B00B960C2
- https://tamgianglagoon.com/non-bai-tho-hue-net-doc-dao-vung-dat-co-do/
- https://vinwonders.com/vi/wonderpedia/news/non-bai-tho-hue/
- https://commons.wikimedia.org/wiki/File:Making_conical_hats_-_Hue_countryside.jpg

## Lựa chọn đã duyệt (22/12/2026)
- Nón ngựa: có chụp bạc, giữ chữ Thọ/Phúc trên chụp, bỏ chữ thêu đỏ; quai vải đen đầu tím.
- Nón Huế: bài thơ, họa tiết sen + cầu Trường Tiền tự vẽ, không chữ; quai lụa tím.
