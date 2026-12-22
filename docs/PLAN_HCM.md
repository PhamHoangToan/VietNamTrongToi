# Kế hoạch: thu hẹp dự án về TP. Hồ Chí Minh (sau sáp nhập)

Trạng thái hiện tại: bản đồ `/space` đã chỉ còn TP.HCM (168 đơn vị cấp xã, Côn Đảo, 2 địa danh). Các phần còn lại vẫn nói về cả nước. Nguyên tắc giữ nguyên: không bịa dữ liệu, mỗi mục có nguồn và trạng thái (VERIFIED / CROSS_CHECKED / UNVERIFIED / PLACEHOLDER / MISSING), không đọc được nguồn thì ghi MISSING và hỏi lại.

## Cần chủ dự án quyết định trước (chặn giai đoạn 2 trở đi)

| # | Câu hỏi | Đề xuất mặc định |
|---|---------|------------------|
| Q1 | Tên dự án trên web | Giữ "Việt Nam trong Tôi", thêm dòng phụ "TP. Hồ Chí Minh" (tên cuộc thi cố định) |
| Q2 | Trang chủ lá cờ | Giữ (quốc kỳ vẫn đúng) |
| Q3 | Bốn mô hình 3D văn hóa (trống đồng, nón lá, áo dài, đàn bầu, gốm Bát Tràng) | Giữ nón lá, áo dài, đàn bầu; bỏ trống đồng, gốm Bát Tràng nếu không gắn với TP.HCM, hoặc dán nhãn "biểu tượng chung" |
| Q4 | Địa danh thuộc Bình Dương, Bà Rịa - Vũng Tàu cũ (nay trong TP.HCM) có đưa vào không | Có, vì đã nằm trong ranh giới thành phố |

## Giai đoạn 1: sửa ngay chỗ đang sai (không cần quyết định)

1. `/credits`: bỏ phần Hoàng Sa, Trường Sa; ghi nguồn ranh giới 168 đơn vị (HDX), địa hình Copernicus, lưu ý diện tích 6.747 km² so với số báo chí 6.772 km², chưa đọc văn bản gốc.
2. Tiêu đề trang: `/space` đã đổi; kiểm tra metadata các trang còn lại và `layout.tsx` sau khi có Q1.
3. Dọn máy chủ (cần bạn đồng ý): xóa `vietnam-trong-toi-site.zip` và các file `vn-*` cũ trong `public_html`.

## Giai đoạn 2: địa danh (cần Q4)

1. Thu thập địa danh ứng viên trong thành phố, mỗi nơi lấy từ nguồn chính thức (Cục Di sản văn hóa, Sở VHTT TP.HCM, UNESCO nếu có): Côn Đảo (di tích quốc gia đặc biệt), Bến Nhà Rồng, Nhà thờ Đức Bà, Bưu điện Trung tâm, Chợ Bến Thành, các di tích ở Bình Dương và Bà Rịa - Vũng Tàu cũ. Đây chỉ là danh sách ứng viên để tra, chưa phải dữ liệu.
2. Với từng nơi: mô tả diễn đạt lại kèm liên kết nguồn; tọa độ đối chiếu Wikidata và OSM, ghi mức lệch; bản ghi trong `locations.json` có `status`, `coordinatesStatus`. Nơi nào tọa độ lệch quá 1 km thì không đặt pin (như Hạ Long trước đây).
3. Bỏ khỏi `locations.json` các địa danh ngoài thành phố (Thăng Long, Huế, Hội An, Đền Hùng, Lũng Cú, Hạ Long) hoặc chuyển sang `archive`; cập nhật trang `/history` đang dùng danh sách này.
4. Đổi bộ lọc `mapLocations` từ khung bao sang kiểm tra đa giác thành phố khi có địa danh sát ranh giới.

## Giai đoạn 3: nội dung các trang

Mỗi trang viết lại từ nguồn chính thống; không có nguồn thì ghi MISSING, không điền.

1. **Lịch sử** (`historical-timeline.json`, `historical-figures.json`): mốc Sài Gòn - Gia Định, đổi tên 1976, sáp nhập 2025. Nguồn: Cổng TTĐT TP.HCM, Thư viện Pháp luật cho văn bản. Nhân vật chỉ giữ người có liên hệ trực tiếp và đã đọc nguồn.
2. **Văn hóa** (`culture.json`, `artifacts.json`): di sản phi vật thể của TP.HCM (ví dụ Đờn ca tài tử Nam Bộ, tra danh mục Cục Di sản); thuyền thúng thay bằng hiện vật có thật ở thành phố nếu cần. Áp dụng quyết định Q3 cho mô hình 3D.
3. **Tương lai** (`future-vietnam.json`): chỉ chiến lược, nghị quyết, quy hoạch chính thức của TP.HCM (tra Cổng TTĐT, Quyết định phê duyệt); không dự báo, không hình minh họa dự đoán.
4. **Câu đố**: viết lại 20 câu từ dữ liệu đã có nguồn ở các mục trên; mỗi câu ghi nguồn; không nhắc địa danh ngoài phạm vi.
5. **Bức tường lời nhắn**: đổi tiêu đề "Lời nhắn gửi TP. Hồ Chí Minh"; 10 lời nhắn mẫu vẫn là PLACEHOLDER, giữ dán nhãn.
6. **Trang trải nghiệm** và tiêu đề các trang: đổi tên cho khớp Q1.

## Giai đoạn 4: hồ sơ dữ liệu và tài liệu

1. `data-sources.json`: một bản ghi cho mỗi bộ dữ liệu mới (nguồn, giấy phép, trạng thái, ngày kiểm tra).
2. README: mục "Còn thiếu và việc cần làm" cập nhật; docs/PROJECT_PLAN.md ghi thay đổi phạm vi.
3. Tải văn bản gốc Nghị quyết 202/2025/QH15 và 1685/NQ-UBTVQH15 (cần đồng ý tải) để đối chiếu diện tích và số đơn vị.

## Giai đoạn 5: kiểm tra và phát hành

`tsc`, `lint`, build tĩnh; mở từng trang trên máy kiểm tra không còn nhắc nội dung ngoài phạm vi; kiểm tra điện thoại (mô phỏng); commit; deploy và push chỉ khi bạn nói.

## Rủi ro và việc chưa biết

- Một số trang nguồn (UNESCO, Cục Di sản) có thể chặn truy cập tự động: sẽ ghi MISSING thay vì suy đoán.
- Viết lại toàn bộ nội dung tốn thời gian nhất; nên làm từng trang và deploy từng bước.
- Dữ liệu HDX không ghi đơn vị cấp xã thuộc địa phương cũ nào nên chưa thể tô riêng ba khu.
