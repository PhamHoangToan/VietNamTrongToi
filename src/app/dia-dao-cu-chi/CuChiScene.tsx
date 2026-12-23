"use client";
import { Canvas, useThree } from "@react-three/fiber";
import { Html, OrbitControls, useGLTF, useProgress } from "@react-three/drei";
import { Suspense, useEffect, useMemo, useRef } from "react";
import { PerspectiveCamera, Vector3, type Object3D } from "three";
import type { OrbitControls as Controls } from "three-stdlib";
import type { Show, View } from "./CuChiViewer";

// ?v=N: máy chủ cho cache tệp mô hình 7 ngày, tăng N mỗi khi đổi tệp .glb
const BASE = "/assets/models/dia-dao-cu-chi";
type Visible = (name: string) => boolean;

// Các tệp chung một gốc toạ độ nên đặt thẳng vào cảnh. mirror: nhân đôi vỏ hầm qua mặt cắt để khép ống khi đứng bên trong.
function Part({ file, visible, mirror = false }: { file: string; visible: Visible; mirror?: boolean }) {
  const { scene } = useGLTF(`${BASE}/${file}.glb?v=3`);
  const invalidate = useThree((s) => s.invalidate);
  const other = useMemo(() => (mirror ? scene.clone(true) : null), [scene, mirror]);
  useEffect(() => {
    const apply = (root: Object3D) => root.children.forEach((o) => (o.visible = visible(o.name)));
    apply(scene);
    if (other) apply(other);
    invalidate();
  }, [scene, other, visible, invalidate]);
  return (
    <>
      <primitive object={scene} />
      {other && <primitive object={other} scale={[1, 1, -1]} />}
    </>
  );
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
      target.sub(position).setLength(0.2).add(position); // tâm xoay sát mắt: kéo chuột là nhìn quanh
    } else {
      // màn hình hẹp: lùi camera ra để không bị cắt hai bên
      position.sub(target).multiplyScalar(Math.max(1, 1.6 / aspect)).add(target);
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
      enablePan={!view.inside}
      enableZoom={!view.inside}
      minDistance={view.inside ? 0 : 3}
      maxDistance={view.inside ? Infinity : 160}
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

// đèn ấm trong hầm (không nằm trong GLB)
const LAMPS: [number, number, number][] = [
  [-13, -2.6, -0.2], [-7.5, -2.6, -0.2], [-4.5, -2.1, -0.5], [1.5, -2.6, -0.2], [10, -2.6, -0.2],
  [-10, -5, -0.5], [1, -5, -0.5], [9, -5, -0.5], [-4, -8.6, -0.2], [4, -8.6, -0.2], [-0.6, -2.6, -5],
];

export default function CuChiScene({ view, request, show }: { view: View; request: number; show: Show }) {
  const inside = !!view.inside;
  const soil = inside || show.soil;
  const { levels, lidsOpen } = show;
  const visible = useMemo(() => {
    const level = (name: string) => {
      const n = name.match(/LEVEL_0(\d)/);
      return inside || !n || levels[Number(n[1]) - 1];
    };
    return {
      surface: (name: string) => {
        if (inside) return !/^(SOIL_|SURFACE_|nap_)/.test(name);
        if (!soil) return false;
        if (/^nap_\d_(mo|dong)/.test(name)) return name.includes("_mo") === lidsOpen;
        return true;
      },
      tunnel: level,
      interior: (name: string) => !inside && level(name),
    };
  }, [inside, soil, levels, lidsOpen]);

  return (
    <>
      <Canvas frameloop="demand" dpr={[1, 1.5]} camera={{ fov: 24, near: 0.05, far: 500 }}>
        <hemisphereLight args={["#e4eeff", "#7a5c40", inside ? 1.4 : 1.8]} />
        <directionalLight position={[-12, 25, 30]} intensity={inside ? 0 : 1.8} />
        {LAMPS.map((p) => (
          <pointLight key={p.join()} position={p} color="#ffb870" intensity={inside ? 6 : 2} distance={7} />
        ))}
        {view.ben ? (
          <Suspense key={view.ben} fallback={null}>
            <Part file={view.ben} visible={() => true} />
          </Suspense>
        ) : (
          <>
            {/* mỗi phần một Suspense: phần đang tải không làm phần đã có biến mất */}
            <Suspense fallback={null}>
              <Part file="surface" visible={visible.surface} />
            </Suspense>
            <Suspense fallback={null}>
              <Part key={String(inside)} file="tunnel-network" visible={visible.tunnel} mirror={inside} />
            </Suspense>
            <Suspense fallback={null}>
              <Part file="underground-interior" visible={visible.interior} />
            </Suspense>
            {!inside &&
              levels.map(
                (on, i) =>
                  on && (
                    <Html key={i} position={[-16.6, 0.6 - 3 * (i + 1), 0.3]} zIndexRange={[5, 0]} className="pointer-events-none">
                      <span className="whitespace-nowrap rounded bg-vn-deep/90 px-2 py-0.5 text-xs">Tầng {i + 1}</span>
                    </Html>
                  ),
              )}
          </>
        )}
        <Rig view={view} request={request} />
      </Canvas>
      <Loading />
    </>
  );
}
