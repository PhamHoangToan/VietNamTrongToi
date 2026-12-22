"use client";
import { useEffect } from "react";
import { useThree } from "@react-three/fiber";
import gsap from "gsap";
import type { OrbitControls as OrbitControlsImpl } from "three/examples/jsm/controls/OrbitControls.js";
import { useMapStore } from "@/store/useMapStore";
import { getLocation, hasPin } from "@/lib/locations";
import { heightAt, lngLatToXZ } from "@/components/3d/maps/VietnamMap";

const OVERVIEW_BASE = { pos: { x: 0, y: 9.3, z: 6.5 }, target: { x: 0, y: 0, z: -0.3 } };

// Màn hình dọc (điện thoại) có góc nhìn ngang hẹp nên phải lùi camera để thấy cả đất liền lẫn hai quần đảo.
// 2.6 là nửa bề rộng (đơn vị cảnh) cần nhìn thấy; 0.414 = tan(45°/2); giới hạn hệ số trong 1–1.5.
export function overviewFor(aspect: number) {
  const k = Math.min(1.5, Math.max(1, 2.6 / (0.414 * aspect) / 10.1));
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
      pos = { x, y: y + 1.3, z: z + 1.6 };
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
  }, [selectedId, resetTick, camera, controls]);

  return null;
}
