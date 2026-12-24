"use client";
import { Canvas, useThree } from "@react-three/fiber";
import { Html, OrbitControls, useGLTF, useProgress } from "@react-three/drei";
import { Suspense, useEffect, useRef } from "react";
import { Mesh, MeshStandardMaterial, PerspectiveCamera, Vector3 } from "three";
import type { OrbitControls as Controls } from "three-stdlib";
import type { View } from "./RungSacViewer";
import { light } from "@/lib/theme";

// ?v=N: máy chủ cho cache tệp mô hình 7 ngày, tăng N mỗi khi đổi tệp .glb
const URL = "/assets/models/rung-sac/complete.glb?v=1";

const LABELS: { text: string; position: [number, number, number] }[] = [
  { text: "Sạp kho", position: [5.1, 3, 0.5] },
  { text: "Chưng cất nước ngọt", position: [-4.6, 2.4, -0.8] },
  { text: "Hầm nổi", position: [-9.6, 2, 0.6] },
  { text: "Rừng sau các đợt rải chất độc hóa học", position: [-11, 6.5, -9] },
];

// Mỗi phần là một node ART10_<tên>_node ngay dưới gốc.
function Diorama({ hidden }: { hidden: string[] }) {
  const { scene } = useGLTF(URL);
  const invalidate = useThree((s) => s.invalidate);
  useEffect(() => {
    // nước phù sa: độ nhám gốc gần gương, không có environment map nên nhìn xiên bị trắng bệch
    scene.getObjectByName("ART10_WATERWAYS_node")?.traverse((o) => {
      if (!(o instanceof Mesh)) return;
      const m = o.material as MeshStandardMaterial;
      m.roughnessMap = null; // roughness nhân với texture, phải bỏ texture mới tăng được
      m.roughness = 0.5;
      m.needsUpdate = true;
    });
  }, [scene]);
  useEffect(() => {
    scene.children.forEach((o) => (o.visible = !hidden.some((n) => o.name === `ART10_${n}_node`)));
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
    // màn hình hẹp: lùi camera ra để không bị cắt hai bên
    camera.position.set(...view.position).sub(target).multiplyScalar(Math.max(1, 1.6 / aspect)).add(target);
    camera.fov = view.fov;
    camera.updateProjectionMatrix();
    c.target.copy(target);
    c.update();
    invalidate();
  }, [view, request, aspect, invalidate]);

  return <OrbitControls ref={controls} minDistance={2} maxDistance={140} maxPolarAngle={Math.PI * 0.52} />;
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

export default function RungSacScene({ view, request, hidden }: { view: View; request: number; hidden: string[] }) {
  return (
    <>
      <Canvas frameloop="demand" dpr={[1, 1.5]} camera={{ fov: 24, near: 0.1, far: 500 }}>
        <hemisphereLight args={[light.sky, light.ground, 2]} />
        <directionalLight position={[-14, 26, 18]} intensity={2.6} color={light.sun} />
        {/* đèn phụ phía trước: không có thì mặt cắt bùn tối */}
        <directionalLight position={[4, 3, 30]} intensity={1.2} />
        <Suspense fallback={null}>
          <Diorama hidden={hidden} />
          {!hidden.includes("LABELS") &&
            LABELS.map((l) => (
              <Html key={l.text} position={l.position} center zIndexRange={[5, 0]} className="pointer-events-none">
                <span className="whitespace-nowrap rounded bg-vn-deep/90 px-2 py-0.5 text-xs">{l.text}</span>
              </Html>
            ))}
        </Suspense>
        <Rig view={view} request={request} />
      </Canvas>
      <Loading />
    </>
  );
}
