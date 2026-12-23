"use client";
import { Canvas, useThree } from "@react-three/fiber";
import { OrbitControls, useGLTF, useProgress } from "@react-three/drei";
import { Suspense, useEffect, useRef } from "react";
import { PerspectiveCamera, Vector3 } from "three";
import type { OrbitControls as Controls } from "three-stdlib";
import type { View } from "./DinhViewer";

// ?v=N: máy chủ cho cache tệp mô hình 7 ngày, tăng N mỗi khi đổi tệp .glb
const BASE = "/assets/models/dinh-doc-lap";

// Ba tệp chung một gốc toạ độ nên đặt thẳng vào cảnh, không co hay dời.
function Part({ file, visible = true, room }: { file: string; visible?: boolean; room?: string }) {
  const { scene } = useGLTF(`${BASE}/${file}.glb?v=3`);
  const invalidate = useThree((s) => s.invalidate);
  useEffect(() => {
    if (room) scene.children.forEach((o) => (o.visible = o.name.startsWith(room)));
    invalidate();
  }, [scene, room, visible, invalidate]);
  return <primitive object={scene} visible={visible} />;
}

function Rig({ view, request }: { view: View; request: number }) {
  const aspect = useThree((s) => s.size.width / s.size.height);
  const invalidate = useThree((s) => s.invalidate);
  const controls = useRef<Controls>(null);
  const inside = !!view.room;
  const distance = new Vector3(...view.position).distanceTo(new Vector3(...view.target));

  useEffect(() => {
    const c = controls.current;
    if (!c) return;
    const camera = c.object as PerspectiveCamera;
    const target = new Vector3(...view.target);
    // màn hình dọc: lùi camera ra để mặt tiền không bị cắt hai bên
    const back = inside ? 1 : Math.max(1, 1.5 / aspect);
    camera.position.set(...view.position).sub(target).multiplyScalar(back).add(target);
    camera.fov = view.fov;
    camera.updateProjectionMatrix();
    c.target.copy(target);
    c.update();
    invalidate();
  }, [view, request, aspect, inside, invalidate]);

  // trong phòng chỉ cho xoay một góc hẹp để camera không xuyên tường
  return (
    <OrbitControls
      ref={controls}
      enablePan={!inside}
      minDistance={inside ? 1 : 8}
      maxDistance={inside ? distance : 500}
      minAzimuthAngle={inside ? -0.35 : -Infinity}
      maxAzimuthAngle={inside ? 0.35 : Infinity}
      minPolarAngle={inside ? 1.25 : 0}
      maxPolarAngle={inside ? 1.75 : 1.52}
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

export default function DinhScene({ view, request, building, grounds }: { view: View; request: number; building: boolean; grounds: boolean }) {
  const inside = !!view.room;
  return (
    <>
      <Canvas frameloop="demand" dpr={[1, 1.5]} camera={{ fov: 40, near: 0.3, far: 2000 }}>
        <hemisphereLight args={["#dfeaff", "#6b6250", inside ? 1.4 : 1.2]} />
        <ambientLight intensity={inside ? 0.7 : 0.25} />
        <directionalLight position={[60, 100, 80]} intensity={inside ? 0.6 : 2.2} />
        {/* mỗi phần một Suspense: phần đang tải không làm phần đã có biến mất */}
        {!inside && (
          <>
            <Suspense fallback={null}>
              <Part file="toa-nha" visible={building} />
            </Suspense>
            <Suspense fallback={null}>
              <Part file="khuon-vien" visible={grounds} />
            </Suspense>
          </>
        )}
        {inside && (
          <Suspense fallback={null}>
            <Part file="noi-that" room={view.room} />
          </Suspense>
        )}
        <Rig view={view} request={request} />
      </Canvas>
      <Loading />
    </>
  );
}
