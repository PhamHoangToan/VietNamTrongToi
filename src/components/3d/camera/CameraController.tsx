"use client";
import { useEffect } from "react";
import { useThree } from "@react-three/fiber";
import gsap from "gsap";
import type { OrbitControls as OrbitControlsImpl } from "three/examples/jsm/controls/OrbitControls.js";
import { useMapStore } from "@/store/useMapStore";
import { getLocation, hasPin } from "@/lib/locations";
import { heightAt, lngLatToXZ } from "@/components/3d/maps/CityMap";
import { clusterCenter } from "@/components/3d/maps/SaBan";

const OVERVIEW_BASE = { pos: { x: 0, y: 10.8, z: 5.2 }, target: { x: 0, y: 0, z: 0.1 } };

// Màn hình dọc (điện thoại) có góc nhìn ngang hẹp nên phải lùi camera để thấy trọn bề ngang thành phố.
// 2.4 là nửa bề rộng (đơn vị cảnh) cần nhìn thấy; 0.414 = tan(45°/2); 12 xấp xỉ khoảng cách camera ở toàn cảnh; giới hạn hệ số trong 1–1.5.
export function overviewFor(aspect: number) {
  const k = Math.min(1.5, Math.max(1, 2.4 / (0.414 * aspect) / 12));
  const { pos, target } = OVERVIEW_BASE;
  return {
    target,
    pos: { x: pos.x, y: target.y + (pos.y - target.y) * k, z: target.z + (pos.z - target.z) * k },
  };
}

// Bay camera tới địa danh được chọn; quay về toàn cảnh khi bỏ chọn.
export default function CameraController() {
  const camera = useThree((s) => s.camera);
  const controls = useThree((s) => s.controls) as OrbitControlsImpl | null;
  const selectedId = useMapStore((s) => s.selectedId);
  const resetTick = useMapStore((s) => s.resetTick);
  const cluster = useMapStore((s) => s.cluster);

  useEffect(() => {
    if (!controls) return;
    const loc = getLocation(selectedId);
    const overview = overviewFor(window.innerWidth / window.innerHeight);
    let pos = overview.pos;
    let target = overview.target;
    if (loc && hasPin(loc) && loc.coordinates) {
      const { x, z } = lngLatToXZ(loc.coordinates.lng, loc.coordinates.lat);
      const y = heightAt(loc.coordinates.lng, loc.coordinates.lat);
      target = { x, y, z };
      pos = { x, y: y + 2.0, z: z + 2.6 };
    } else if (cluster) {
      const c = clusterCenter(cluster.ids);
      target = { x: c.x, y: 0, z: c.z };
      pos = { x: c.x, y: 1.9, z: c.z + 2.3 };
    } else if (resetTick === 0 && selectedId === null && Math.abs(camera.position.y - overview.pos.y) < 0.5 && Math.abs(camera.position.z - overview.pos.z) < 0.5) {
      return; // đang ở toàn cảnh, không cần bay
    }
    gsap.killTweensOf(camera.position);
    gsap.killTweensOf(controls.target);
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      camera.position.set(pos.x, pos.y, pos.z);
      controls.target.set(target.x, target.y, target.z);
      controls.update();
      return;
    }
    const opts = { duration: 1.6, ease: "power2.inOut", onUpdate: () => controls.update() };
    gsap.to(camera.position, { ...pos, ...opts });
    gsap.to(controls.target, { ...target, ...opts });
  }, [selectedId, resetTick, cluster, camera, controls]);

  return null;
}
