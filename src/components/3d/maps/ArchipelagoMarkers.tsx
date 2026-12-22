"use client";
import { useFrame, useThree } from "@react-three/fiber";
import { Vector3 } from "three";
import paracel from "@/data/geo/paracel.json";
import spratly from "@/data/geo/spratly.json";
import { lngLatToXZ } from "./VietnamMap";

// Hoàng Sa: điểm theo tọa độ chính thức (từng đảo/đá/bãi). Không vẽ đa giác hay ranh giới biển.
// Trường Sa: nhãn đặt tại tâm phạm vi nguồn nêu; các điểm là tâm 12 vùng đảo trong gói HDX (không đầy đủ, chưa có tên).
const e = spratly.extent;
export const ARCHIPELAGO_LABELS = [
  { text: "Quần đảo Hoàng Sa (Việt Nam)", ...lngLatToXZ(112.2, 16.7) },
  { text: "Quần đảo Trường Sa (Việt Nam)", ...lngLatToXZ((e.westLng + e.eastLng) / 2, (e.southLat + e.northLat) / 2) },
];

const v = new Vector3();

// Chiếu điểm 3D ra màn hình và dời nhãn DOM (không dùng drei <Html> vì gây lỗi unmount root với React 19).
export function LabelProjector({ labels }: { labels: React.RefObject<(HTMLElement | null)[]> }) {
  const { camera, size } = useThree();
  useFrame(() => {
    ARCHIPELAGO_LABELS.forEach((l, i) => {
      const el = labels.current[i];
      if (!el) return;
      v.set(l.x, 0.15, l.z).project(camera);
      // Giữ nhãn trong khung hình để không bị cắt ở màn hình hẹp.
      const half = el.offsetWidth / 2 + 4;
      const px = Math.min(size.width - half, Math.max(half, ((v.x + 1) / 2) * size.width));
      el.style.transform = `translate(${px}px, ${((1 - v.y) / 2) * size.height}px) translate(-50%, -50%)`;
      el.style.visibility = v.z < 1 ? "visible" : "hidden";
    });
  });
  return null;
}

export default function ArchipelagoMarkers() {
  return (
    <group>
      {[...paracel.features, ...spratly.features].map((f) => {
        const { x, z } = lngLatToXZ(f.lng, f.lat);
        return (
          <mesh key={f.id} position={[x, 0.03, z]}>
            <sphereGeometry args={[0.018, 8, 8]} />
            <meshStandardMaterial color="#f4b942" />
          </mesh>
        );
      })}
    </group>
  );
}
