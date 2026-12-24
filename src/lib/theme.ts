// Màu cho code JS/three.js (không đọc được biến CSS).
// Bảng màu giao diện nằm ở src/app/globals.css (@theme); các màu thương hiệu dưới đây PHẢI khớp với đó.
export const brand = {
  red: "#b91f24",
  gold: "#f4b942",
  cream: "#f7ebd3",
  sky: "#bfeaf0",
} as const;

// Màu riêng của cảnh bản đồ 3D.
export const scene = {
  sea: "#0a4f66",
  cloud: "#ffffff",
  border: "#ffffff",
  borderHighlight: "#ffd166",
  // thấp → cao (đồng bằng → đỉnh núi)
  terrain: ["#8fd16a", "#3f9a55", "#d8c26a", "#a8693f", brand.cream],
} as const;

// Ánh sáng chung của các trang mô hình 3D (Dốc Cây Cám, Rừng Sác, Võ Thị Sáu, Minh Đạm).
export const light = {
  sky: "#dbe8ff",
  ground: "#6a543c",
  sun: "#fff0d8",
} as const;
