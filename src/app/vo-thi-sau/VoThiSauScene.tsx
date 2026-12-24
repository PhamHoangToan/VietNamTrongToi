"use client";
import { Canvas, type RootState, useThree } from "@react-three/fiber";
import { OrbitControls, useGLTF, useProgress } from "@react-three/drei";
import { Suspense, useEffect, useRef } from "react";
import { PerspectiveCamera, PMREMGenerator, Vector3 } from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import type { OrbitControls as Controls } from "three-stdlib";
import type { View } from "./VoThiSauViewer";
import { light } from "@/lib/theme";

// ?v=N: máy chủ cho cache tệp mô hình 7 ngày, tăng N mỗi khi đổi tệp .glb
const URL = "/assets/models/vo-thi-sau/complete.glb?v=1";
const WORKS = ["NHA_LUU_NIEM", "TUONG_DAI", "DEN_THO"];

// Ba công trình là ba nút có tên; "CANH_QUAN" là mọi thứ còn lại trong hai sa bàn.
function Diorama({ hidden }: { hidden: string[] }) {
  const { scene } = useGLTF(URL);
  const invalidate = useThree((s) => s.invalidate);
  useEffect(() => {
    for (const name of [...WORKS, "de_trung_bay"]) {
      const o = scene.getObjectByName(name);
      if (o) o.visible = !hidden.includes(name);
    }
    for (const name of ["SA_BAN_NHA_LUU_NIEM", "SA_BAN_CONG_VIEN"])
      scene.getObjectByName(name)?.children.forEach((o) => {
        if (!WORKS.includes(o.name)) o.visible = !hidden.includes("CANH_QUAN");
      });
    invalidate();
  }, [scene, hidden, invalidate]);
  return <primitive object={scene} />;
}

// Vàng và đá bóng cần môi trường phản chiếu; dựng tại chỗ, không tải HDR từ ngoài.
function addReflections({ gl, scene }: RootState) {
  const pmrem = new PMREMGenerator(gl);
  scene.environment = pmrem.fromScene(new RoomEnvironment()).texture;
  scene.environmentIntensity = 0.5;
  pmrem.dispose();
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
    // màn hình hẹp: lùi camera ra để không bị cắt hai bên (trong nhà thì không lùi, sẽ xuyên vách)
    const back = view.id === "noi-that" ? 1 : Math.max(1, 1.6 / aspect);
    camera.position.set(...view.position).sub(target).multiplyScalar(back).add(target);
    camera.fov = view.fov;
    camera.updateProjectionMatrix();
    c.target.copy(target);
    c.update();
    invalidate();
  }, [view, request, aspect, invalidate]);

  return <OrbitControls ref={controls} minDistance={2} maxDistance={450} maxPolarAngle={Math.PI * 0.52} />;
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

export default function VoThiSauScene({ view, request, hidden }: { view: View; request: number; hidden: string[] }) {
  return (
    <>
      <Canvas frameloop="demand" dpr={[1, 1.5]} camera={{ fov: 25, near: 0.3, far: 1500 }} onCreated={addReflections}>
        <hemisphereLight args={[light.sky, light.ground, 1]} />
        <directionalLight position={[45, 60, 75]} intensity={2.2} color={light.sun} />
        <Suspense fallback={null}>
          <Diorama hidden={hidden} />
        </Suspense>
        <Rig view={view} request={request} />
      </Canvas>
      <Loading />
    </>
  );
}
