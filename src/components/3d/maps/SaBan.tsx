"use client";
import { Suspense, useRef, useState } from "react";
import { useFrame } from "@react-three/fiber";
import { Html } from "@react-three/drei";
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

// Tâm cụm địa danh trong cảnh (x, z là trung bình; y theo địa hình ở đó).
export function clusterCenter(ids: string[]) {
  const pts = ids.map((id) => getLocation(id)?.coordinates).filter((c) => !!c).map((c) => lngLatToXZ(c!.lng, c!.lat));
  const x = pts.reduce((a, p) => a + p.x, 0) / pts.length;
  const z = pts.reduce((a, p) => a + p.z, 0) / pts.length;
  return { x, z };
}

const MINI = 0.3; // cạnh sa bàn thu nhỏ trong cụm
const RING = 0.55; // bán kính vòng xếp quanh tâm cụm

function Mini({ id, x, y, z }: { id: string; x: number; y: number; z: number }) {
  const g = useRef<Group>(null);
  const [hover, setHover] = useState(false);
  const saBan = SA_BAN[id];
  useFrame((_, dt) => {
    const o = g.current;
    if (!o) return;
    const want = hover ? MINI * 1.25 : MINI;
    o.scale.setScalar(o.scale.x + (want - o.scale.x) * Math.min(1, dt * 8));
    o.rotation.y += dt * 0.4;
  });
  const set = (v: boolean) => {
    setHover(v);
    document.body.style.cursor = v ? "pointer" : "";
  };
  return (
    <group position={[x, y + LIFT + 0.1, z]}>
      <group
        ref={g}
        scale={0.01}
        onClick={(e) => {
          e.stopPropagation();
          set(false);
          useMapStore.getState().setSelected(id);
        }}
        onPointerOver={(e) => {
          e.stopPropagation();
          set(true);
        }}
        onPointerOut={() => set(false)}
      >
        {saBan ? (
          <Suspense fallback={null}>
            <Model url={saBan.url} />
          </Suspense>
        ) : (
          <mesh>
            <sphereGeometry args={[0.2, 12, 12]} />
            <meshStandardMaterial color="#f4b942" />
          </mesh>
        )}
      </group>
      <Html position={[0, MINI * 0.75, 0]} center className="pointer-events-none whitespace-nowrap rounded bg-vn-deep/90 px-2 py-0.5 text-xs font-medium text-vn-cream">
        {getLocation(id)?.titleVi}
      </Html>
    </group>
  );
}

// Bấm vào cụm pin sát nhau: các sa bàn thu nhỏ xếp vòng quanh; bấm một cái thì nó phóng to như khi chọn thường và hiện nội dung.
export function ClusterSaBan({ ready }: { ready: boolean }) {
  const cluster = useMapStore((s) => s.cluster);
  const hidden = useMapStore((s) => s.saBanHidden);
  if (!ready || !cluster || hidden) return null;
  const c = clusterCenter(cluster.ids);
  const y = Math.max(...cluster.ids.map((id) => { const k = getLocation(id)!.coordinates!; return heightAt(k.lng, k.lat); }));
  const n = cluster.ids.length;
  return (
    <>
      {cluster.ids.map((id, i) => {
        const a = (i / n) * Math.PI * 2 - Math.PI / 2;
        return <Mini key={id} id={id} x={c.x + Math.cos(a) * RING} y={y} z={c.z + Math.sin(a) * RING} />;
      })}
    </>
  );
}
