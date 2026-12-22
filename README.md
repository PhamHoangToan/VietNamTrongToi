# Việt Nam trong tôi

Website 3D tương tác giới thiệu đất nước, lịch sử, văn hóa và định hướng tương lai của Việt Nam.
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
| `/space` | Bản đồ 3D tương tác: 8 địa danh, Hoàng Sa, Trường Sa |
| `/history` | 5 giai đoạn, 5 nhân vật |
| `/culture` | 6 hiện vật, 6 chủ đề di sản phi vật thể |
| `/future` | 4 chủ đề tương lai (chỉ mục tiêu, cam kết, kế hoạch chính thức) |
| `/experience` | Quiz 20 câu, tường lời nhắn |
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
6. Bản đồ: ranh giới hành chính không phải ranh giới chủ quyền trên biển. Không tự vẽ hình đảo Hoàng Sa, Trường Sa.

## Dữ liệu nằm ở đâu

| Tệp | Nội dung |
|---|---|
| `src/data/locations.json` | 8 địa danh: mô tả, ý nghĩa, tọa độ (trạng thái riêng cho tọa độ), nguồn nội dung và nguồn tọa độ |
| `src/data/historical-timeline.json`, `historical-figures.json` | lịch sử |
| `src/data/artifacts.json`, `culture.json` | văn hóa |
| `src/data/future-vietnam.json` | tương lai |
| `src/data/quiz.json` | 20 câu hỏi; `basedOn` chỉ rõ mục nội dung câu hỏi dựa vào |
| `src/data/sample-messages.json` | 10 lời nhắn mẫu (`PLACEHOLDER`, do dự án soạn) |
| `public/assets/data/vn-provinces.geojson` | ranh giới 34 tỉnh, thành phố hiện hành (hover hiện tên tỉnh trên /space) |
| `src/data/geo/paracel.json` | 36 điểm Hoàng Sa từ bảng tọa độ của UBND huyện Hoàng Sa |
| `src/data/geo/spratly.json` | Trường Sa: chỉ có phạm vi vùng, chưa có tọa độ từng đảo |
| `src/data/registry/*.json` | nguồn, giấy phép, trạng thái của mọi dữ liệu và tài nguyên |

### Thêm một địa danh
Thêm một phần tử vào `locations.json`. Địa danh chỉ có pin khi `coordinates` có giá trị và `coordinatesStatus` là đã xác minh. Chỉ hiện mô tả khi `status` đã xác minh.

### Thêm câu hỏi quiz
Thêm vào `quiz.json` với 4 lựa chọn, `correctIndex`, lời giải, nguồn và `basedOn`. Câu hỏi chỉ nên dựa trên nội dung đã xác minh có trong site.

## Bản đồ 3D

- Ranh giới đất liền: HDX/FAO (CC BY-IGO), đã đơn giản hóa thành `public/assets/data/vn-mainland.geojson`.
- Độ cao: Copernicus DEM GLO-90, 63 ô 1°×1°, ghép bằng trung bình khối 40×40 thành `vn-terrain.png` (R=G=B là độ cao chia 3200 m nhân 255, kênh alpha là mặt nạ đất liền); thông số trong `vn-terrain.json`.
- Độ cao đã làm trơn và phóng đại 0,35 lần nên chỉ mang tính minh họa.
- Lưới địa hình được dựng khi chạy trong trình duyệt (`components/3d/maps/VietnamMap.tsx`). Phép chiếu equirectangular, tâm 106°Đ, 16°B.
- **Tái tạo dữ liệu bản đồ**: các script nằm trong `scripts/data/` (cần Python 3 và `pip install -r scripts/data/requirements.txt`):

  ```bash
  cd scripts/data
  ./fetch_raw.sh                # tải HDX admin0 và 63 ô Copernicus DEM vào scripts/data/raw (không đưa vào git)
  python3 build_mainland.py     # -> public/assets/data/vn-mainland.geojson
  python3 build_provinces.py    # -> public/assets/data/vn-provinces.geojson (34 tỉnh, thành)
  python3 build_terrain.py      # -> vn-terrain.png, vn-terrain.json
  ```

  Chạy lại trên dữ liệu thô gốc cho kết quả giống hệt từng byte với các tệp đang có trong repo. `fetch_raw.sh` chưa chạy trọn vẹn từ đầu; chỉ mới kiểm tra các đường dẫn tải.
- Camera tổng quan tự lùi theo tỉ lệ màn hình (`overviewFor` trong `camera/CameraController.tsx`).

## Tường lời nhắn

Lưu trong LocalStorage của trình duyệt (khóa `vntt.messages.v1`), không có máy chủ. Có kiểm tra độ dài, loại ký tự lạ, và lọc từ thô tục bằng danh sách ngắn (`src/lib/messages.ts`). Muốn chuyển sang Supabase, thay ba hàm `loadMessages`, `addMessage`, `removeMessage`; chưa cần khóa nào.

## Còn thiếu và việc cần làm

- **Mô hình 3D**: có 5 mô hình diễn họa tự dựng (trống đồng, nón lá, áo dài, đàn bầu, gốm Bát Tràng) tại `public/assets/models/artifacts/`, tạo bằng `blender -b -P scripts/models/build_models.py -- public/assets/models/artifacts` (Blender 5.x). Chúng đơn giản, không phải bản quét hay bản sao chính xác; giấy phép chưa được chủ dự án quyết định. Còn thiếu mô hình thuyền thúng và các địa danh.
- **Hình ảnh, âm thanh, logo, video**: chưa có tệp nào. Nút âm thanh bị vô hiệu vì chưa có tệp. Mô hình dự kiến: trống đồng, nón lá, áo dài, đàn bầu, các công trình; cần ghi rõ là mô hình diễn họa nếu tự dựng.
- **Trường Sa**: cần bảng tọa độ từng đảo từ nguồn chính thức.
- **Hạ Long**: chưa có pin vì tọa độ các nguồn lệch 13,7 km.
- **Đối chiếu UNESCO**: trang UNESCO chặn truy cập tự động nên chưa đối chiếu; tọa độ chưa đối chiếu với nguồn chính thức.
- **Giấy phép các trang nguồn** (Cục Di sản, Bộ VHTTDL...) chưa đọc điều khoản từng trang; nội dung được diễn đạt lại kèm liên kết.
- **Hoàng Sa**: điểm đảo Duy Mộng bị bỏ vì bảng nguồn tự mâu thuẫn.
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
