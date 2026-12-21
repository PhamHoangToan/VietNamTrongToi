"use client";
import { useEffect } from "react";
import { useThree } from "@react-three/fiber";
import gsap from "gsap";
import { overviewFor } from "@/components/3d/camera/CameraController";

// Camera điện ảnh: từ góc rộng tiến gần bản đồ. Bỏ qua animation nếu người dùng chọn giảm chuyển động.
export default function CameraRig() {
  const camera = useThree((s) => s.camera);
  useEffect(() => {
    const end = overviewFor(window.innerWidth / window.innerHeight).pos;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      camera.position.set(end.x, end.y, end.z);
      return;
    }
    gsap.ticker.lagSmoothing(0); // theo thời gian thực, không chậm lại khi máy render thấp fps
    camera.position.set(0, 14, 20);
    const tween = gsap.to(camera.position, { ...end, duration: 4, ease: "power2.inOut" });
    return () => {
      tween.kill();
    };
  }, [camera]);
  return null;
}
