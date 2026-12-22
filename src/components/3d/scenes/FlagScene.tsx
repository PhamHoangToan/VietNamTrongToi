"use client";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { useMemo, useRef } from "react";
import { CanvasTexture, DoubleSide, SRGBColorSpace, type Mesh } from "three";

// Quốc kỳ phủ toàn màn hình: nền đỏ, sao vàng năm cánh ở giữa.
// Đây là nền trang trí: sao nhỏ hơn và thấp hơn tỉ lệ quốc kỳ chuẩn (3/5 chiều cao, ở giữa) để chừa chỗ cho tiêu đề.
// Màu #da251d / #ffff00 là giá trị phổ biến, chưa đối chiếu văn bản pháp quy.
const W = 3;
const H = 2;
const SEG_X = 60;
const SEG_Y = 40;
const CAM_Z = 5.2;
const FOV = 40;
const COVER = 1.3; // phủ dư để mép không lộ khi vải gợn sóng

function flagTexture(aspect: number) {
  const c = document.createElement("canvas");
  c.width = 1200;
  c.height = Math.round(1200 / aspect);
  const g = c.getContext("2d")!;
  g.fillStyle = "#da251d";
  g.fillRect(0, 0, c.width, c.height);
  // khung 2:3 lớn nhất nằm trong vùng nhìn thấy (vùng nhìn thấy = c / COVER)
  const visW = c.width / COVER;
  const visH = c.height / COVER;
  const R = 0.23 * Math.min(visH, visW * 1.2); // nhỏ hơn 3/5 và hạ thấp để không đè lên tiêu đề
  g.fillStyle = "#ffff00";
  g.beginPath();
  for (let i = 0; i < 10; i++) {
    const r = i % 2 === 0 ? R : R * 0.382;
    const a = -Math.PI / 2 + (i * Math.PI) / 5;
    g.lineTo(c.width / 2 + r * Math.cos(a), c.height * 0.6 + r * Math.sin(a));
  }
  g.closePath();
  g.fill();
  const t = new CanvasTexture(c);
  t.colorSpace = SRGBColorSpace;
  t.anisotropy = 4;
  return t;
}

function Flag({ reduced }: { reduced: boolean }) {
  const mesh = useRef<Mesh>(null);
  const size = useThree((s) => s.size);
  const aspect = Math.round((size.width / size.height) * 20) / 20; // làm tròn để không dựng lại texture khi kéo cửa sổ nhẹ
  const visibleH = 2 * CAM_Z * Math.tan((FOV / 2 * Math.PI) / 180);
  const sx = (visibleH * aspect * COVER) / W;
  const sy = (visibleH * COVER) / H;
  const map = useMemo(() => flagTexture(aspect), [aspect]);

  useFrame(({ clock }) => {
    const m = mesh.current;
    if (!m) return;
    const geo = m.geometry;
    const p = geo.attributes.position;
    const t = clock.elapsedTime * 2;
    const amp = reduced ? 0 : 0.35;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i);
      const y = p.getY(i);
      p.setZ(i, amp * (Math.sin(x * 2.2 - t) + 0.4 * Math.sin(x * 4.5 + y * 2.5 - t * 1.4)));
    }
    p.needsUpdate = true;
    geo.computeVertexNormals();
  });

  return (
    <mesh ref={mesh} scale={[sx, sy, 1]}>
      <planeGeometry args={[W, H, SEG_X, SEG_Y]} />
      <meshStandardMaterial map={map} emissiveMap={map} emissive="#ffffff" emissiveIntensity={0.25} side={DoubleSide} roughness={0.85} />
    </mesh>
  );
}

export default function FlagScene() {
  const reduced = typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  return (
    <Canvas camera={{ position: [0, 0, CAM_Z], fov: FOV }} dpr={[1, 2]}>
      <ambientLight intensity={1.0} />
      <directionalLight position={[2, 3, 4]} intensity={1.6} />
      <Flag reduced={reduced} />
    </Canvas>
  );
}
