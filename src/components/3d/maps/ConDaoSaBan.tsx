"use client";
import { Suspense, useRef } from "react";
import { useFrame } from "@react-three/fiber";
import type { Group } from "three";
import { useMapStore } from "@/store/useMapStore";
import { getLocation } from "@/lib/locations";
import { Model } from "@/components/3d/scenes/ModelViewer";
import { heightAt, lngLatToXZ } from "./CityMap";

const ID = "con-dao";
const URL = "/assets/models/con-dao/con-dao-overview.glb";
const SIZE = 0.8; // cạnh lớn nhất của sa bàn, đơn vị cảnh (đảo Côn Đảo trên bản đồ rộng khoảng 0,8)
const LIFT = 0.3; // nâng sa bàn lên trên đảo để phủ lên mà không chìm vào địa hình

function Floating({ x, y, z }: { x: number; y: number; z: number }) {
  const g = useRef<Group>(null);
  useFrame((_, dt) => {
    const o = g.current;
    if (!o) return;
    o.scale.setScalar(o.scale.x + (SIZE - o.scale.x) * Math.min(1, dt * 6)); // phóng ra từ pin
    o.rotation.y += dt * 0.25;
  });
  return (
    <group ref={g} position={[x, y + LIFT, z]} scale={0.01}>
      <Model url={URL} />
    </group>
  );
}

// Bấm pin Côn Đảo thì sa bàn hiện lơ lửng phủ lên đảo; chọn nơi khác hoặc đóng thì biến mất (và chỉ tải tệp khi cần).
export default function ConDaoSaBan({ ready }: { ready: boolean }) {
  const selectedId = useMapStore((s) => s.selectedId);
  const hidden = useMapStore((s) => s.saBanHidden);
  const loc = getLocation(selectedId);
  if (!ready || hidden || selectedId !== ID || !loc?.coordinates) return null;
  const { lat, lng } = loc.coordinates;
  const { x, z } = lngLatToXZ(lng, lat);
  return (
    <Suspense fallback={null}>
      <Floating x={x} y={heightAt(lng, lat)} z={z} />
    </Suspense>
  );
}
