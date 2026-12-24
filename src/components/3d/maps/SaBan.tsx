"use client";
import { Suspense, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import type { Group } from "three";
import { useMapStore } from "@/store/useMapStore";
import { getLocation } from "@/lib/locations";
import { Model } from "@/components/3d/scenes/ModelViewer";
import { heightAt, lngLatToXZ } from "./CityMap";

// ?v=N: máy chủ cho cache tệp mô hình 7 ngày, tăng N mỗi khi đổi tệp .glb để người xem lấy bản mới
// size = cạnh lớn nhất của sa bàn, đơn vị cảnh (đảo Côn Đảo trên bản đồ rộng khoảng 0,8)
export const SA_BAN: Record<string, { url: string; size: number }> = {
  "con-dao": { url: "/assets/models/con-dao/con-dao-overview.glb?v=3", size: 0.8 },
  "ben-nha-rong": { url: "/assets/models/ben-nha-rong/sa-ban.glb?v=3", size: 0.7 },
  "dinh-doc-lap": { url: "/assets/models/dinh-doc-lap/sa-ban.glb?v=3", size: 0.7 },
  "cu-chi": { url: "/assets/models/dia-dao-cu-chi/sa-ban.glb?v=3", size: 0.8 },
  "rung-sac": { url: "/assets/models/rung-sac/sa-ban.glb?v=1", size: 0.8 },
  "doc-cay-cam": { url: "/assets/models/doc-cay-cam/sa-ban.glb?v=1", size: 0.8 },
  "minh-dam": { url: "/assets/models/minh-dam/sa-ban.glb?v=1", size: 0.8 },
  "lang-ong-ba-chieu": { url: "/assets/models/lang-ong/sa-ban.glb?v=1", size: 0.8 },
  "buu-dien-thanh-pho": { url: "/assets/models/buu-dien/sa-ban.glb?v=1", size: 0.7 },
  "nha-tho-duc-ba": { url: "/assets/models/nha-tho-duc-ba/sa-ban.glb?v=1", size: 0.7 },
  "nha-luu-niem-vo-thi-sau": { url: "/assets/models/vo-thi-sau/sa-ban.glb?v=1", size: 0.8 },
};
const LIFT = 0.3; // nâng sa bàn lên trên đảo để phủ lên mà không chìm vào địa hình

function Floating({ url, size, x, y, z }: { url: string; size: number; x: number; y: number; z: number }) {
  const g = useRef<Group>(null);
  useFrame((_, dt) => {
    const o = g.current;
    if (!o) return;
    o.scale.setScalar(o.scale.x + (size - o.scale.x) * Math.min(1, dt * 6)); // phóng ra từ pin
    o.rotation.y += dt * 0.25;
  });
  return (
    <group ref={g} position={[x, y + LIFT, z]} scale={0.01}>
      <Model url={url} />
    </group>
  );
}

// Bấm pin có sa bàn thì mô hình hiện lơ lửng phía trên; chọn nơi khác hoặc đóng thì biến mất (và chỉ tải tệp khi cần).
export default function SaBan({ ready }: { ready: boolean }) {
  const selectedId = useMapStore((s) => s.selectedId);
  const hidden = useMapStore((s) => s.saBanHidden);
  const loc = getLocation(selectedId);
  const saBan = selectedId ? SA_BAN[selectedId] : undefined;
  if (!ready || hidden || !saBan || !loc?.coordinates) return null;
  const { lat, lng } = loc.coordinates;
  const { x, z } = lngLatToXZ(lng, lat);
  return (
    <Suspense fallback={null}>
      <Floating key={saBan.url} {...saBan} x={x} y={heightAt(lng, lat)} z={z} />
    </Suspense>
  );
}
