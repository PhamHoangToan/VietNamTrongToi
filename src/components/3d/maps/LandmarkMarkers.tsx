"use client";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { useMapStore } from "@/store/useMapStore";
import { mapLocations, hasPin } from "@/lib/locations";
import { heightAt, lngLatToXZ } from "./CityMap";
import { brand } from "@/lib/theme";

const items = mapLocations.filter(hasPin);
const HIT = 0.14; // bán kính vùng bấm (đơn vị cảnh), không phụ thuộc cỡ pin để pin nhỏ vẫn dễ bấm
const CLUSTER_PX = 28; // hai pin gần nhau hơn mức này trên màn hình thì coi là một cụm
const PIN = 0.8; // nhỏ để Đức Bà, Bưu điện, Dinh Độc Lập (cách nhau dưới 1 km) không chồng lên nhau

// Phải render sau khi địa hình đã nạp (prop ready) để pin đặt đúng độ cao.
// Chuột: hover làm nổi bật, click mở. Cảm ứng: chạm lần 1 làm nổi bật, chạm lần 2 mở.
export default function LandmarkMarkers({ ready, interactive }: { ready: boolean; interactive: boolean }) {
  const hoveredId = useMapStore((s) => s.hoveredId);
  const selectedId = useMapStore((s) => s.selectedId);
  const { setHovered, setSelected, setCluster } = useMapStore.getState();
  const { camera, size } = useThree();
  if (!ready) return null;

  // Các địa danh (gồm cả địa danh bấm vào) nằm trong CLUSTER_PX quanh pin `id` trên màn hình.
  const nearbyOnScreen = (id: string) => {
    const screen = new Map(
      items.map((l) => {
        const { x, z } = lngLatToXZ(l.coordinates!.lng, l.coordinates!.lat);
        const v = new THREE.Vector3(x, heightAt(l.coordinates!.lng, l.coordinates!.lat) + 0.1 * PIN, z).project(camera);
        return [l.id, { x: (v.x * 0.5 + 0.5) * size.width, y: (-v.y * 0.5 + 0.5) * size.height }] as const;
      }),
    );
    const here = screen.get(id)!;
    return items.filter((l) => Math.hypot(screen.get(l.id)!.x - here.x, screen.get(l.id)!.y - here.y) < CLUSTER_PX).map((l) => l.id);
  };
  return (
    <group>
      {items.map((l) => {
        const { lat, lng } = l.coordinates!;
        const { x, z } = lngLatToXZ(lng, lat);
        const active = interactive && (hoveredId === l.id || selectedId === l.id);
        return (
          <group key={l.id} position={[x, heightAt(lng, lat), z]} scale={PIN}>
            <mesh position={[0, 0.06, 0]}>
              <cylinderGeometry args={[0.004, 0.004, 0.12, 6]} />
              <meshStandardMaterial color={brand.cream} />
            </mesh>
            <mesh position={[0, 0.13, 0]} scale={active ? 1.3 : 1}>
              <sphereGeometry args={[0.03, 12, 12]} />
              <meshStandardMaterial color={active ? brand.gold : brand.red} emissive={active ? brand.gold : brand.red} emissiveIntensity={active ? 0.8 : 0.4} />
            </mesh>
            {interactive && (
              // Vùng bấm lớn hơn pin để dễ trỏ/chạm.
              <mesh
                position={[0, 0.1, 0]}
                visible={false}
                onPointerOver={(e) => {
                  e.stopPropagation();
                  setHovered(l.id);
                  document.body.style.cursor = "pointer";
                }}
                onPointerOut={() => {
                  setHovered(null);
                  document.body.style.cursor = "";
                }}
                onClick={(e) => {
                  e.stopPropagation();
                  const near = nearbyOnScreen(l.id);
                  if (near.length > 1) {
                    const { offsetX, offsetY } = e.nativeEvent as PointerEvent;
                    setCluster({ ids: near, x: offsetX, y: offsetY });
                    return;
                  }
                  const touch = (e.nativeEvent as PointerEvent).pointerType === "touch";
                  if (touch && useMapStore.getState().hoveredId !== l.id) setHovered(l.id);
                  else setSelected(l.id);
                }}
              >
                <sphereGeometry args={[HIT / PIN, 8, 8]} />
              </mesh>
            )}
          </group>
        );
      })}
    </group>
  );
}
