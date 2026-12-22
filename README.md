# Việt Nam trong tôi

Website 3D tương tác về TP. Hồ Chí Minh (sau hợp nhất 2025): bản đồ, lịch sử, văn hóa và mục tiêu phát triển, mọi mục có nguồn.
Khẩu hiệu: *Một hành trình – Ngàn sắc màu – Vạn niềm tự hào*.

Đây là bản MVP. Trọng tâm của dự án là **tính trung thực của dữ liệu**: mọi nội dung đều có nguồn và trạng thái xác minh, không có gì được bịa.

## Chạy dự án

Yêu cầu Node.js (dự án dùng Next.js 16, React 19).

```bash
npm install
npm run dev      # http://localhost:3000
npm run lint
npm run build    # build production, tất cả trang là tĩnh
```

`AGENTS.md` nhắc rằng Next.js 16 có thay đổi so với các bản cũ; khi sửa cấu hình hoặc cách render, đọc tài liệu trong `node_modules/next/dist/docs/`.

## Công nghệ

Next.js 16 (App Router, `cacheComponents`), React 19, React Three Fiber + drei + three, GSAP (camera), Zustand (trạng thái bản đồ), Tailwind CSS 4, font Be Vietnam Pro.

## Các trang

| Đường dẫn | Nội dung |
|---|---|
| `/` | Trang chủ: cảnh 3D nền, tiêu đề, nút bắt đầu |
| `/space` | Bản đồ 3D tương tác TP. Hồ Chí Minh sau sáp nhập: 168 đơn vị cấp xã, địa danh nằm trong thành phố |
| `/history` | 5 giai đoạn, 5 nhân vật |
| `/culture` | 6 hiện vật, 6 chủ đề di sản phi vật thể |
| `/future` | 4 chủ đề tương lai (chỉ mục tiêu, cam kết, kế hoạch chính thức) |
| `/experience` | Quiz 12 câu, tường lời nhắn |
| `/credits` | Ghi công, nguồn, giấy phép, dựng từ registry |

## Cấu trúc mã

```
src/
  app/                 các trang (App Router)
  components/
    3d/                cảnh R3F: maps/, camera/, effects/, scenes/
    layout/            Header
    ui/                panel địa danh, quiz, tường lời nhắn, danh sách nguồn...
  data/                MỌI nội dung dạng JSON (xem bên dưới)
  lib/                 bộ nạp dữ liệu, lọc theo trạng thái xác minh, lưu lời nhắn
  store/               Zustand
  types/data.ts        kiểu dữ liệu và các trạng thái xác minh
public/assets/data/    ranh giới đất liền (GeoJSON) và ảnh độ cao (PNG)
docs/PROJECT_PLAN.md   kế hoạch ban đầu và danh sách tài nguyên còn thiếu
```

## Quy tắc dữ liệu (quan trọng)

Trạng thái xác minh định nghĩa trong `src/types/data.ts`:

- `VERIFIED`, `CROSS_CHECKED`: được hiển thị như sự thật.
- `UNVERIFIED`, `PLACEHOLDER`, `MISSING`: **không** được hiển thị như sự thật. Trang phải ghi rõ trạng thái hoặc ẩn đi (`isConfirmed` trong `src/lib/verification.ts`).

Quy tắc khi thêm hoặc sửa nội dung:

1. Chỉ ghi dữ kiện đã đọc trực tiếp trong nguồn. Ưu tiên cổng chính phủ, Bộ Văn hóa, Thể thao và Du lịch, Cục Di sản văn hóa, UNESCO; Wikidata/OSM chỉ để đối chiếu tọa độ; Wikipedia chỉ để tham khảo.
2. Mỗi mục có `sources` (tên và URL), `status`, và `contentNotes` ghi các chỗ nguồn không thống nhất hoặc chưa đọc được.
3. Không tự điền năm, số liệu, tọa độ khi nguồn không nêu. Để trống và ghi chú.
4. Cập nhật bản ghi tương ứng trong `src/data/registry/data-sources.json` (hoặc `assets.json`): nguồn, giấy phép, trạng thái, `lastChecked`.
5. Phần tương lai chỉ nêu mục tiêu hoặc cam kết chính thức, không nêu kết quả khi chưa đọc số liệu, và không dùng hình ảnh dự báo.
6. Bản đồ: ranh giới hành chính không phải ranh giới chủ quyền trên biển. Không tự vẽ hình dạng: mọi đường ranh lấy từ dữ liệu.

## Dữ liệu nằm ở đâu

| Tệp | Nội dung |
|---|---|
| `src/data/locations.json` | 8 địa danh: mô tả, ý nghĩa, tọa độ (trạng thái riêng cho tọa độ), nguồn nội dung và nguồn tọa độ |
| `src/data/historical-timeline.json`, `historical-figures.json` | lịch sử |
| `src/data/artifacts.json`, `culture.json` | văn hóa |
| `src/data/future-vietnam.json` | tương lai |
| `src/data/quiz.json` | 12 câu hỏi; `basedOn` chỉ rõ mục nội dung câu hỏi dựa vào |
| `src/data/sample-messages.json` | 10 lời nhắn mẫu (`PLACEHOLDER`, do dự án soạn) |
| `public/assets/data/hcm-units.geojson` | ranh giới 168 đơn vị hành chính cấp xã của TP. Hồ Chí Minh sau sáp nhập (hover hiện tên trên /space) |
| `src/data/registry/*.json` | nguồn, giấy phép, trạng thái của mọi dữ liệu và tài nguyên |

### Thêm một địa danh
Thêm một phần tử vào `locations.json`. Địa danh chỉ có pin khi `coordinates` có giá trị và `coordinatesStatus` là đã xác minh. Chỉ hiện mô tả khi `status` đã xác minh.

### Thêm câu hỏi quiz
Thêm vào `quiz.json` với 4 lựa chọn, `correctIndex`, lời giải, nguồn và `basedOn`. Câu hỏi chỉ nên dựa trên nội dung đã xác minh có trong site.

## Bản đồ 3D

- Bản đồ chỉ gồm TP. Hồ Chí Minh sau sáp nhập (TP.HCM, Bình Dương, Bà Rịa - Vũng Tàu cũ, kể cả Côn Đảo). Ranh giới và 168 đơn vị cấp xã: HDX/FAO (CC BY-IGO), thành `hcm-units.geojson`.
- Độ cao: Copernicus DEM GLO-90, trung bình khối 8×8 thành `hcm-terrain.png` (R=G=B là độ cao chia 700 m nhân 255, kênh alpha là mặt nạ trong ranh giới thành phố); thông số trong `hcm-terrain.json`.
- Độ cao đã làm trơn và phóng đại khoảng 14 lần nên chỉ mang tính minh họa.
- Lưới địa hình được dựng khi chạy trong trình duyệt (`components/3d/maps/CityMap.tsx`). Phép chiếu equirectangular, tâm 106,95°Đ, 10,07°B.
- **Tái tạo dữ liệu bản đồ**: các script nằm trong `scripts/data/` (cần Python 3 và `pip install -r scripts/data/requirements.txt`):

  ```bash
  cd scripts/data
  ./fetch_raw.sh                # tải gói HDX và các ô Copernicus DEM phủ thành phố vào scripts/data/raw (không đưa vào git)
  python3 build_hcm.py          # -> hcm-units.geojson, hcm-terrain.png, hcm-terrain.json
  ```

  Chạy lại trên dữ liệu thô gốc cho kết quả giống hệt từng byte với các tệp đang có trong repo. `fetch_raw.sh` chưa chạy trọn vẹn từ đầu; chỉ mới kiểm tra các đường dẫn tải.
- Camera tổng quan tự lùi theo tỉ lệ màn hình (`overviewFor` trong `camera/CameraController.tsx`).

## Tường lời nhắn

Lưu trong LocalStorage của trình duyệt (khóa `vntt.messages.v1`), không có máy chủ. Có kiểm tra độ dài, loại ký tự lạ, và lọc từ thô tục bằng danh sách ngắn (`src/lib/messages.ts`). Muốn chuyển sang Supabase, thay ba hàm `loadMessages`, `addMessage`, `removeMessage`; chưa cần khóa nào.

## Còn thiếu và việc cần làm

- **Mô hình 3D**: có 5 mô hình diễn họa tự dựng (trống đồng, nón lá, áo dài, đàn bầu, gốm Bát Tràng) tại `public/assets/models/artifacts/`, tạo bằng `blender -b -P scripts/models/build_models.py -- public/assets/models/artifacts` (Blender 5.x). Chúng đơn giản, không phải bản quét hay bản sao chính xác; giấy phép chưa được chủ dự án quyết định. Còn thiếu mô hình thuyền thúng và các địa danh.
- **Hình ảnh, âm thanh, logo, video**: chưa có tệp nào. Nút âm thanh bị vô hiệu vì chưa có tệp. Mô hình dự kiến: trống đồng, nón lá, áo dài, đàn bầu, các công trình; cần ghi rõ là mô hình diễn họa nếu tự dựng.
- **TP. Hồ Chí Minh**: HDX không ghi đơn vị cấp xã thuộc địa phương cũ nào; diện tích trong dữ liệu (6.746,9 km²) lệch khoảng 0,4% so với số báo chí đưa (khoảng 6.772,6 km²); chưa đọc văn bản gốc (Nghị quyết 202/2025/QH15, 1685/NQ-UBTVQH15).
- **Hoàng Sa, Trường Sa**: đã gỡ khỏi bản đồ theo yêu cầu thu hẹp phạm vi; dữ liệu cũ vẫn ở lịch sử git (commit `061f6e3`).
- **Hạ Long**: chưa có pin vì tọa độ các nguồn lệch 13,7 km.
- **Đối chiếu UNESCO**: trang UNESCO chặn truy cập tự động nên chưa đối chiếu; tọa độ chưa đối chiếu với nguồn chính thức.
- **Giấy phép các trang nguồn** (Cục Di sản, Bộ VHTTDL...) chưa đọc điều khoản từng trang; nội dung được diễn đạt lại kèm liên kết.
- Chưa đo hiệu năng trên thiết bị thật; chưa thử cảm ứng thật (chạm hai lần để mở địa danh).
- Giai đoạn lịch sử 1945–1975 và tiểu sử Hồ Chí Minh chưa có nguồn đã đọc.
- Chưa triển khai (Vercel dự kiến), chưa chọn tên miền, chưa có luật cuộc thi hay hạn nộp.
- Lời nhắn mẫu và nội dung quiz chưa có người ngoài dự án rà soát.

## Triển khai

`npm run deploy` dựng bản tĩnh (`STATIC_EXPORT=1`, thư mục `out/`), nén, tải lên cPanel bằng API, giải nén vào `public_html` rồi xóa zip tạm (`scripts/deploy.sh`, cần `curl`, `jq`, `zip`; cùng cách làm với script deploy của devai.id.vn).

1. Trong cPanel: Bảo mật, Quản lý Mã thông báo API, tạo token (chỉ hiện một lần).
2. Sao chép `.env.deploy.example` thành `.env.deploy` (đã `.gitignore`), điền `CPANEL_HOST`, `CPANEL_USER`, `CPANEL_TOKEN`.
3. `npm run deploy:build` chỉ đóng gói để kiểm tra, không kết nối; `npm run deploy` để đẩy lên thật.

Zip tạm được tải vào `~/tmp` (ngoài thư mục web). Script không xóa tệp cũ trong `public_html`; giải nén ghi đè tệp trùng tên. Đã thử với máy chủ API giả cục bộ (kiểm tra tiêu đề xác thực, thứ tự upload, giải nén, xóa zip, và thoát lỗi khi sai token); chưa thử với cPanel thật. Với Vercel dùng `npm run build` bình thường.
