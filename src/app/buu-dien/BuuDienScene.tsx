"use client";
import { Canvas, useThree, type ThreeEvent } from "@react-three/fiber";
import { OrbitControls, useGLTF, useProgress } from "@react-three/drei";
import { Suspense, useEffect, useRef } from "react";
import { Object3D, PerspectiveCamera, Vector3 } from "three";
import type { OrbitControls as Controls } from "three-stdlib";
import { PARTS, type View } from "./BuuDienViewer";
import { light } from "@/lib/theme";

// ?v=N: máy chủ cho cache tệp mô hình 7 ngày, tăng N mỗi khi đổi tệp .glb
const BASE = "/assets/models/buu-dien/";

// bấm vào vật nào thì sang góc nhìn đó (tên nút trong GLB)
function viewFor(object: Object3D | null, point: Vector3) {
  for (let o = object; o; o = o.parent) {
    if (o.name.startsWith("BanDo_SaiGon")) return "ban-do-1892";
    if (o.name.startsWith("BanDo_DienTin")) return "ban-do-1936";
    if (o.name === "clock") return "dong-ho";
  }
  // cửa chính: vùng dưới mái hiên
  return Math.abs(point.x) < 4 && point.y < 4.5 && point.z > -1 && point.z < 3 ? "sanh" : null;
}

function Model({ file, hidden, onPick }: { file: string; hidden: string[]; onPick: (id: string) => void }) {
  const { scene } = useGLTF(`${BASE}${file}?v=1`);
  const invalidate = useThree((s) => s.invalidate);
  useEffect(() => {
    scene.traverse((o) => {
      if (PARTS.some((p) => p.id === o.name)) o.visible = !hidden.includes(o.name);
    });
    invalidate();
  }, [scene, hidden, invalidate]);
  const click = (e: ThreeEvent<MouseEvent>) => {
    e.stopPropagation();
    if (e.delta > 4) return; // vừa kéo để xoay
    const id = viewFor(e.object, e.point);
    if (id) onPick(id);
  };
  return <primitive object={scene} onClick={click} />;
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
    // trong nhà không lùi được, nên màn hình hẹp thì mở rộng góc nhìn
    camera.fov = view.inside ? Math.min(95, view.fov * Math.max(1, 1 / aspect) ** 0.7) : view.fov;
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

export default function BuuDienScene({ view, request, hidden, onPick }: { view: View; request: number; hidden: string[]; onPick: (id: string) => void }) {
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
          <Model file={view.inside ? "trong.glb" : "ngoai.glb"} hidden={view.inside ? [] : hidden} onPick={onPick} />
        </Suspense>
        <Rig view={view} request={request} />
      </Canvas>
      <Loading />
    </>
  );
}
