"use client";
import { Canvas, useThree } from "@react-three/fiber";
import { OrbitControls, useGLTF, useProgress } from "@react-three/drei";
import { Suspense, useEffect, useRef } from "react";
import { PerspectiveCamera, Vector3 } from "three";
import type { OrbitControls as Controls } from "three-stdlib";
import { PARTS, type Mode, type View } from "./MinhDamViewer";
import { light } from "@/lib/theme";

// ?v=N: máy chủ cho cache tệp mô hình 7 ngày, tăng N mỗi khi đổi tệp .glb
const URL = "/assets/models/minh-dam/complete.glb?v=1";
const SECTIONS = ["TONG_QUAN", "KHU_DAI_DIEN", "DA_CHE", "HANG", "CAN_CU", "TUONG_NIEM"];
// những thứ của hiện nay, ẩn khi xem thời kỳ kháng chiến
// TQ_BIEN là mặt biển nên không nằm trong danh sách; HANG_*_BIEN là biển hiệu
const MODERN = /(_DUONG|_CONG_TRINH)$|^HANG_\w+_BIEN$/;

// glTF không lưu trạng thái ẩn: trang tự bật đúng khu, đúng thời kỳ.
function Diorama({ view, mode, moc, hidden }: { view: View; mode: Mode; moc: string; hidden: string[] }) {
  const { scene } = useGLTF(URL);
  const invalidate = useThree((s) => s.invalidate);
  useEffect(() => {
    const off = PARTS.filter((p) => hidden.includes(p.id));
    scene.traverse((o) => {
      const n = o.name;
      let on = !off.some((p) => p.match.test(n));
      if (SECTIONS.includes(n)) on = n === view.section;
      else if (/^HANG_(HUYEN_DOI|QUAN_Y|HUYEN_UY)$/.test(n)) on = n === view.cave;
      else if (mode !== "nay" && MODERN.test(n)) on = false;
      else if (n === "TQ_MOC_1933") on = mode === "moc" && moc === "1933";
      o.visible = on;
    });
    invalidate();
  }, [scene, view, mode, moc, hidden, invalidate]);
  return <primitive object={scene} />;
}

function Rig({ view, request }: { view: View; request: number }) {
  const aspect = useThree((s) => s.size.width / s.size.height);
  const invalidate = useThree((s) => s.invalidate);
  const controls = useRef<Controls>(null);

  useEffect(() => {
    const c = controls.current;
    if (!c) return;
    const camera = c.object as PerspectiveCamera;
    const target = new Vector3(...view.target);
    // màn hình hẹp: lùi camera ra để không bị cắt hai bên
    camera.position.set(...view.position).sub(target).multiplyScalar(Math.max(1, 1.6 / aspect)).add(target);
    camera.fov = view.fov;
    camera.updateProjectionMatrix();
    c.target.copy(target);
    c.update();
    invalidate();
  }, [view, request, aspect, invalidate]);

  return <OrbitControls ref={controls} minDistance={2} maxDistance={400} maxPolarAngle={Math.PI * 0.52} />;
}

function Loading() {
  const { active, progress } = useProgress();
  if (!active) return null;
  return (
    <p role="status" className="pointer-events-none absolute left-1/2 top-3 -translate-x-1/2 rounded bg-vn-deep/90 px-3 py-1.5 text-sm">
      Đang tải mô hình… {Math.round(progress)}%
    </p>
  );
}

export default function MinhDamScene({ view, request, mode, moc, hidden }: { view: View; request: number; mode: Mode; moc: string; hidden: string[] }) {
  return (
    <>
      <Canvas frameloop="demand" dpr={[1, 1.5]} camera={{ fov: 25, near: 0.3, far: 1500 }}>
        <hemisphereLight args={[light.sky, light.ground, 1.6]} />
        <directionalLight position={[45, 70, 55]} intensity={2.4} color={light.sun} />
        <directionalLight position={[-55, 40, -10]} intensity={0.9} color={light.sun} />
        <Suspense fallback={null}>
          <Diorama view={view} mode={mode} moc={moc} hidden={hidden} />
        </Suspense>
        <Rig view={view} request={request} />
      </Canvas>
      <Loading />
    </>
  );
}
