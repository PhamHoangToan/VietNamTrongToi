"use client";
import { useFrame, useThree } from "@react-three/fiber";
import { useLayoutEffect, useRef } from "react";
import { Color, Object3D, Vector3, type InstancedMesh } from "three";
import { useMapStore } from "@/store/useMapStore";
import points from "@/data/geo/archipelago-points.json";
import spratly from "@/data/geo/spratly.json";
import { lngLatToXZ } from "./VietnamMap";

// Hoàng Sa: điểm theo tọa độ chính thức (từng đảo/đá/bãi). Không vẽ đa giác hay ranh giới biển.
// Trường Sa: nhãn đặt tại tâm phạm vi nguồn nêu; hình đảo vẽ từ 12 đa giác trong gói HDX (IslandMeshes, không đầy đủ, chưa có tên).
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

interface Point {
  id: string;
  archipelago: string;
  nameVi: string | null;
  nameOther: string | null;
  lat: number;
  lng: number;
  status: string;
}
const POINTS = (points as { features: Point[] }).features;
const tagOf = (p: Point) =>
  `${p.nameVi ?? `Chưa có tên tiếng Việt trong nguồn${p.nameOther ? ` (tên khác: ${p.nameOther})` : ""}`} · ${p.archipelago === "paracel" ? "Hoàng Sa" : "Trường Sa"}${p.status === "UNVERIFIED" ? " · chưa xác minh" : ""}`;

const dummy = new Object3D();
const OFFICIAL = new Color("#f4b942");
const OTHER = new Color("#ffe9a8");

// Mỗi điểm đảo/đá/bãi là một thể hiện của một lưới duy nhất (hơn 290 điểm). Di chuột tới điểm để xem tên.
export default function ArchipelagoMarkers({ interactive = false }: { interactive?: boolean }) {
  const ref = useRef<InstancedMesh>(null);
  const setIsland = useMapStore((s) => s.setIsland);
  useLayoutEffect(() => {
    const m = ref.current;
    if (!m) return;
    POINTS.forEach((p, i) => {
      const { x, z } = lngLatToXZ(p.lng, p.lat);
      dummy.position.set(x, 0.03, z);
      dummy.updateMatrix();
      m.setMatrixAt(i, dummy.matrix);
      m.setColorAt(i, p.status === "UNVERIFIED" ? OTHER : OFFICIAL);
    });
    m.instanceMatrix.needsUpdate = true;
    if (m.instanceColor) m.instanceColor.needsUpdate = true;
  }, []);
  return (
    <instancedMesh
      ref={ref}
      args={[undefined, undefined, POINTS.length]}
      onPointerMove={
        interactive
          ? (e) => {
              e.stopPropagation();
              if (e.instanceId !== undefined) setIsland(tagOf(POINTS[e.instanceId]));
            }
          : undefined
      }
      onPointerOut={interactive ? () => setIsland(null) : undefined}
    >
      <sphereGeometry args={[0.024, 10, 10]} />
      <meshStandardMaterial />
    </instancedMesh>
  );
}
