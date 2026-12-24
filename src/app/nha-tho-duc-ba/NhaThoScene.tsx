"use client";
import { Canvas, useThree } from "@react-three/fiber";
import { OrbitControls, useGLTF, useProgress } from "@react-three/drei";
import { Suspense, useEffect, useRef, useState } from "react";
import { PerspectiveCamera, Vector3 } from "three";
import type { OrbitControls as Controls } from "three-stdlib";
import { PARTS, type View } from "./NhaThoViewer";
import { light } from "@/lib/theme";

// ?v=N: máy chủ cho cache tệp mô hình 7 ngày, tăng N mỗi khi đổi tệp .glb
const BASE = "/assets/models/nha-tho-duc-ba/";

function Model({ file, hidden }: { file: string; hidden: string[] }) {
  const { scene } = useGLTF(`${BASE}${file}?v=1`);
  const invalidate = useThree((s) => s.invalidate);
  useEffect(() => {
    scene.traverse((o) => {
      if (PARTS.some((p) => p.id === o.name)) o.visible = !hidden.includes(o.name);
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
    const position = new Vector3(...view.position);
    const target = new Vector3(...view.target);
    if (view.inside) {
      // trong nhà: tâm xoay sát máy quay để kéo là nhìn quanh, không đi xuyên tường
      target.sub(position).setLength(1).add(position);
    } else {
      // màn hình hẹp: lùi camera ra để không bị cắt hai bên
      position.sub(target).multiplyScalar(Math.max(1, 1.2 / aspect)).add(target);
    }
    camera.position.copy(position);
    camera.fov = view.fov;
    camera.updateProjectionMatrix();
    c.target.copy(target);
    c.update();
    invalidate();
  }, [view, request, aspect, invalidate]);

  return (
    <OrbitControls
      ref={controls}
      minDistance={view.inside ? 0.3 : 3}
      maxDistance={view.inside ? 3 : 420}
      maxPolarAngle={Math.PI * (view.inside ? 0.88 : 0.52)}
    />
  );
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

export default function NhaThoScene({ view, request, hidden }: { view: View; request: number; hidden: string[] }) {
  // thành phần này chỉ chạy phía trình duyệt (ssr: false)
  const [mobile] = useState(() => window.matchMedia("(pointer: coarse), (max-width: 767px)").matches);
  return (
    <>
      <Canvas frameloop="demand" dpr={[1, 1.5]} camera={{ fov: 35, near: 0.2, far: 1500 }}>
        {view.inside ? (
          <>
            <hemisphereLight args={["#fff1d6", "#8a6440", 2.1]} />
            <directionalLight position={[6, 30, 20]} intensity={0.6} color={light.sun} />
          </>
        ) : (
          <>
            <hemisphereLight args={[light.sky, light.ground, 1.6]} />
            <directionalLight position={[60, 90, 70]} intensity={2.2} color={light.sun} />
            <directionalLight position={[-70, 40, -30]} intensity={0.7} color={light.sun} />
          </>
        )}
        <Suspense fallback={null}>
          {view.inside ? <Model file="trong.glb" hidden={[]} /> : <Model file={mobile ? "ngoai-dt.glb" : "ngoai.glb"} hidden={view.only ? PARTS.map((p) => p.id).filter((id) => id !== view.only) : hidden} />}
        </Suspense>
        <Rig view={view} request={request} />
      </Canvas>
      <Loading />
    </>
  );
}
