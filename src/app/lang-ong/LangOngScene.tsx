"use client";
import { Canvas, useThree } from "@react-three/fiber";
import { OrbitControls, useGLTF, useProgress } from "@react-three/drei";
import { Suspense, useEffect, useRef, useState } from "react";
import { PerspectiveCamera, Vector3 } from "three";
import type { OrbitControls as Controls } from "three-stdlib";
import { PARTS, type View } from "./LangOngViewer";
import { light } from "@/lib/theme";

// ?v=N: máy chủ cho cache tệp mô hình 7 ngày, tăng N mỗi khi đổi tệp .glb
const BASE = "/assets/models/lang-ong/";

function Model({ file, hidden }: { file: string; hidden: string[] }) {
  const { scene } = useGLTF(`${BASE}${file}?v=1`);
  const invalidate = useThree((s) => s.invalidate);
  useEffect(() => {
    scene.traverse((o) => {
      if (PARTS.some((p) => p.id === o.name)) o.visible = !hidden.includes(o.name);
      // nội thất ẩn theo miếu thờ
      if (o.name === "noi-that") o.visible = !hidden.includes("dien");
    });
    invalidate();
  }, [scene, hidden, invalidate]);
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
    // màn hình hẹp: lùi camera ra để không bị cắt hai bên (trong nhà thì không lùi, sẽ xuyên tường)
    camera.position.set(...view.position).sub(target).multiplyScalar(view.inside ? 1 : Math.max(1, 1.6 / aspect)).add(target);
    camera.fov = view.fov;
    camera.updateProjectionMatrix();
    c.target.copy(target);
    c.update();
    invalidate();
  }, [view, request, aspect, invalidate]);

  return <OrbitControls ref={controls} minDistance={0.5} maxDistance={320} maxPolarAngle={Math.PI * 0.52} />;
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

export default function LangOngScene({ view, request, festival, hidden }: { view: View; request: number; festival: boolean; hidden: string[] }) {
  // thành phần này chỉ chạy phía trình duyệt (ssr: false)
  const [mobile] = useState(() => window.matchMedia("(pointer: coarse), (max-width: 767px)").matches);
  return (
    <>
      <Canvas frameloop="demand" dpr={[1, 1.5]} camera={{ fov: 35, near: 0.2, far: 900 }}>
        <hemisphereLight args={[light.sky, light.ground, 1.7]} />
        <directionalLight position={[45, 70, 55]} intensity={2.2} color={light.sun} />
        <directionalLight position={[-55, 40, -10]} intensity={0.8} color={light.sun} />
        <Suspense fallback={null}>
          <Model file={mobile ? "complete-mobile.glb" : "complete.glb"} hidden={hidden} />
        </Suspense>
        {festival && (
          <Suspense fallback={null}>
            <Model file="le.glb" hidden={hidden} />
          </Suspense>
        )}
        <Rig view={view} request={request} />
      </Canvas>
      <Loading />
    </>
  );
}
