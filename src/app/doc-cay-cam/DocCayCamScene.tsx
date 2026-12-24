"use client";
import { Canvas, type RootState, useThree } from "@react-three/fiber";
import { OrbitControls, useGLTF, useProgress } from "@react-three/drei";
import { Suspense, useEffect, useRef } from "react";
import { PerspectiveCamera, PMREMGenerator, Vector3 } from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";
import type { OrbitControls as Controls } from "three-stdlib";
import type { Mode, View } from "./DocCayCamViewer";
import { light } from "@/lib/theme";

// ?v=N: máy chủ cho cache tệp mô hình 7 ngày, tăng N mỗi khi đổi tệp .glb
const URL = "/assets/models/doc-cay-cam/complete.glb?v=1";

// glTF không lưu trạng thái ẩn: trang tự bật đúng lớp của chế độ đang xem, để hai thời kỳ không lẫn vào nhau.
function Diorama({ mode, hidden }: { mode: Mode; hidden: string[] }) {
  const { scene } = useGLTF(URL);
  const invalidate = useThree((s) => s.invalidate);
  useEffect(() => {
    const show = (name: string, on: boolean) => {
      const o = scene.getObjectByName(name);
      if (o) o.visible = on && !hidden.includes(name);
    };
    show("DIA_HINH", mode !== "1954");
    show("DE_TRUNG_BAY", mode !== "1954");
    show("HIEN_TRANG", mode === "nay");
    show("LICH_SU_1947", mode === "1947");
    show("KHONG_GIAN_1954", mode === "1954");
    for (const name of ["KHU_TUONG_NIEM", "CAY_2025", "NHA_DAN", "CAY_TRONG_SAN", "CAY_1947"]) show(name, true);
    invalidate();
  }, [scene, mode, hidden, invalidate]);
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
    // màn hình hẹp: lùi camera ra để không bị cắt hai bên (trong nhà bia thì không lùi, sẽ xuyên cột)
    const back = view.id === "nha-bia" ? 1 : Math.max(1, 1.6 / aspect);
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

export default function DocCayCamScene({ view, request, mode, hidden }: { view: View; request: number; mode: Mode; hidden: string[] }) {
  return (
    <>
      <Canvas frameloop="demand" dpr={[1, 1.5]} camera={{ fov: 25, near: 0.3, far: 1500 }} onCreated={addReflections}>
        <hemisphereLight args={[light.sky, light.ground, 1]} />
        <directionalLight position={[45, 60, 75]} intensity={2.2} color={light.sun} />
        <Suspense fallback={null}>
          <Diorama mode={mode} hidden={hidden} />
        </Suspense>
        <Rig view={view} request={request} />
      </Canvas>
      <Loading />
    </>
  );
}
