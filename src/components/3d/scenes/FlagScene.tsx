"use client";
import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { useMemo, useRef } from "react";
import { CanvasTexture, DoubleSide, SRGBColorSpace, type Mesh } from "three";

// Quốc kỳ: nền đỏ, sao vàng năm cánh, tỉ lệ 2:3; đường kính đường tròn ngoại tiếp sao = 3/5 chiều cao.
// Màu #da251d / #ffff00 là giá trị phổ biến, chưa đối chiếu với văn bản pháp quy nên ghi ở trang Nguồn khi có.
const W = 3;
const H = 2;
const SEG_X = 60;
const SEG_Y = 40;

function flagTexture() {
  const c = document.createElement("canvas");
  c.width = 1200;
  c.height = 800;
  const g = c.getContext("2d")!;
  g.fillStyle = "#da251d";
  g.fillRect(0, 0, c.width, c.height);
  const R = c.height * 0.3;
  g.fillStyle = "#ffff00";
  g.beginPath();
  for (let i = 0; i < 10; i++) {
    const r = i % 2 === 0 ? R : R * 0.382;
    const a = -Math.PI / 2 + (i * Math.PI) / 5;
    g.lineTo(c.width / 2 + r * Math.cos(a), c.height / 2 + r * Math.sin(a));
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
  const map = useMemo(() => flagTexture(), []);
  const size = useThree((s) => s.size);
  const aspect = size.width / size.height;
  // cột cờ ở mép trái nên chỉ phần xa cột mới bay
  useFrame(({ clock }) => {
    const m = mesh.current;
    if (!m) return;
    const geo = m.geometry;
    const p = geo.attributes.position;
    const t = clock.elapsedTime * 2.2;
    const amp = reduced ? 0 : 0.22;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i);
      const y = p.getY(i);
      const k = (x + W / 2) / W;
      p.setZ(i, amp * k * (Math.sin(x * 2.6 - t) + 0.35 * Math.sin(x * 5 + y * 2 - t * 1.4)));
    }
    p.needsUpdate = true;
    geo.computeVertexNormals();
    m.rotation.y = reduced ? 0 : Math.sin(clock.elapsedTime * 0.4) * 0.08;
  });
  const visibleW = 2 * 5.2 * Math.tan((20 * Math.PI) / 180) * aspect; // camera z=5.2, fov=40
  const visibleH = 2 * 5.2 * Math.tan((20 * Math.PI) / 180);
  // chừa phần trên cho tiêu đề và nút: cờ chiếm tối đa ~40% chiều cao màn hình
  const fit = Math.min(1, (visibleW * 0.85) / (W + 0.1), (visibleH * 0.4) / H);
  return (
    <group scale={fit} position={[0, -0.7, 0]}>
      <mesh position={[-W / 2 - 0.04, -0.4, 0]}>
        <cylinderGeometry args={[0.035, 0.035, H + 1.3, 12]} />
        <meshStandardMaterial color="#d9c9a3" metalness={0.5} roughness={0.4} />
      </mesh>
      <mesh ref={mesh}>
        <planeGeometry args={[W, H, SEG_X, SEG_Y]} />
        <meshStandardMaterial map={map} emissiveMap={map} emissive="#ffffff" emissiveIntensity={0.25} side={DoubleSide} roughness={0.85} />
      </mesh>
    </group>
  );
}

export default function FlagScene() {
  const reduced = typeof window !== "undefined" && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  return (
    <Canvas camera={{ position: [0, 0, 5.2], fov: 40 }} dpr={[1, 2]}>
      <ambientLight intensity={1.1} />
      <directionalLight position={[2, 3, 4]} intensity={1.6} />
      <Flag reduced={reduced} />
    </Canvas>
  );
}
