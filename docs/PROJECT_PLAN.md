# VIỆT NAM TRONG TÔI – Phase 1: Audit, Plan, Missing Assets

Ngày: 2026-12-21. Nguồn yêu cầu: `Ke_hoach_website_3D_Viet_Nam_trong_Toi_v1.1.docx`.

## 1. Kết quả kiểm tra repository

| Hạng mục | Hiện trạng |
|---|---|
| Source code | **Không có.** Thư mục chỉ chứa file kế hoạch `.docx` (và file khóa tạm của Word `~$...docx`, do file đang mở). |
| Git | Chưa là git repo. |
| Framework, dependencies | Chưa có `package.json`. |
| Asset 3D, ảnh, âm thanh, video | Không có file nào. |
| Môi trường | Node v24.21.0, npm có; pnpm chưa cài. |

Kết luận: đây là dự án mới hoàn toàn. Theo prompt, cần bạn duyệt trước khi khởi tạo Next.js.

## 2. Kế hoạch triển khai (đề xuất)

| Phase | Việc chính | Kết quả kiểm tra |
|---|---|---|
| 2. Design system | Tailwind theme (8 màu), Be Vietnam Pro (`next/font`, subset vietnamese), layout, navigation | Dấu tiếng Việt hiển thị đúng; tương tác tương phản WCAG AA |
| 3. Nền 3D | R3F scene, camera GSAP, bản đồ VN (extrude từ GeoJSON), ánh sáng, loading/error | Chạy mượt, có fallback WebGL |
| 4. Nội dung | 5 khu vực, panel địa danh, viewer hiện vật, timeline, quiz, tường thông điệp | Mọi nút hoạt động; mọi nội dung có nguồn |
| 5. Tối ưu | Nén GLB, lazy-load, DPR, mobile, a11y, reduced-motion | Ngân sách: tải ~3 giây (4G), GLB dưới 5 MB, khoảng 30 fps |
| 6. Bàn giao | `next build`, README, asset inventory, danh sách việc còn thiếu | Build sạch, không lỗi console |

Rủi ro chính: bản đồ 3D (cần dữ liệu ranh giới chuẩn, gồm Hoàng Sa, Trường Sa) và nguồn mô hình 3D có giấy phép. Nên làm MVP: bản đồ + 3 đến 4 hiện vật trước.

## 3. Sitemap

```
/                 Trang chủ (hero 3D, nút BẮT ĐẦU HÀNH TRÌNH)
/space            Bản đồ 3D, địa danh, ba miền
/culture          Bảo tàng số, hiện vật 3D, lễ hội, ẩm thực
/history          Timeline tương tác
/future           Việt Nam tương lai
/experience       Quiz, nhận diện địa danh, tường thông điệp
/credits          Ghi công và nguồn
```

## 4. Kiến trúc component

```
src/components/3d/   scenes/HeroScene, maps/VietnamMap + Marker, landmarks/*,
                     artifacts/ArtifactViewer (OrbitControls, Suspense), camera/CameraRig (GSAP), effects/Clouds
src/components/ui/   InfoPanel, Timeline, Quiz, MessageWall, LoadingScreen, AudioToggle, ErrorBoundary
src/components/layout/ Header, Nav
src/data/            locations, landmarks, artifacts, historical-timeline, culture, future-vietnam (.json, có sources[])
src/store/           Zustand: selected location, audio, reducedMotion
```

Canvas dùng `next/dynamic` với `ssr:false`; mô hình tải qua `useGLTF` khi cần.

## 5. Tài nguyên còn thiếu

**Bắt buộc, chặn tiến độ**
1. Dữ liệu địa lý Việt Nam (GeoJSON ranh giới đất liền, đảo, Hoàng Sa, Trường Sa) từ nguồn chính thống kèm giấy phép, và có thể thêm dữ liệu độ cao (DEM) nếu muốn địa hình núi.
2. Tọa độ và thông tin xác minh của 8 địa danh trong kế hoạch.
3. Thông tin cuộc thi: thể lệ, tiêu chí, hạn nộp, đối tượng.
4. Nội dung có nguồn: lịch sử (mốc, sự kiện, nhân vật), văn hóa, tương lai, câu hỏi quiz.

**Mô hình 3D (GLB), hiện chưa có file nào**
- Bản đồ VN (tôi có thể tự dựng từ GeoJSON).
- 6 hiện vật: trống đồng Đông Sơn, nón lá, áo dài, gốm Bát Tràng, đàn bầu, thuyền thúng.
- 8 di tích và địa danh: Hoàng thành Thăng Long, Đại Nội Huế, Hội An, Đền Hùng, Củ Chi, Dinh Độc Lập, Lũng Cú, Vịnh Hạ Long.
- Nếu chưa có: dùng placeholder được ghi rõ (theo quy tắc của prompt).

**Khác**
- Ảnh minh họa và ảnh nền có quyền sử dụng; nhạc nền, âm thanh môi trường; video (nên có); logo.
- Quyết định: ngôn ngữ (chỉ tiếng Việt hay thêm tiếng Anh), Supabase hay lưu tạm trên trình duyệt cho tường thông điệp, hosting (đề xuất Vercel), tên miền.

## 6. Việc cần bạn duyệt trước Phase 2
1. Khởi tạo Next.js (App Router, TypeScript, Tailwind) ngay trong thư mục này, với package manager npm.
2. Chấp nhận phạm vi MVP và placeholder cho mô hình chưa có.
3. Chốt các quyết định ở mục "Khác".
