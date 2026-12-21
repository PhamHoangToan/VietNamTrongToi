"use client";
import { Canvas } from "@react-three/fiber";
import { OrbitControls, useGLTF } from "@react-three/drei";
import { Suspense, useMemo } from "react";
import { Box3, Vector3 } from "three";

// Chuẩn hóa mô hình: đưa tâm về gốc và co về cao/rộng tối đa 1 đơn vị để khung hình luôn vừa.
function Model({ url }: { url: string }) {
  const { scene } = useGLTF(url);
  const obj = useMemo(() => {
    const o = scene.clone(true);
    const box = new Box3().setFromObject(o);
    const size = box.getSize(new Vector3());
    const c = box.getCenter(new Vector3());
    const k = 1 / Math.max(size.x, size.y, size.z);
    o.position.sub(c).multiplyScalar(k);
    o.scale.multiplyScalar(k);
    return o;
  }, [scene]);
  return <primitive object={obj} />;
}

// Xem mô hình GLB: xoay bằng chuột hoặc cảm ứng, tự quay chậm.
export default function ModelViewer({ url, label }: { url: string; label: string }) {
  return (
    <div role="img" aria-label={label} className="h-72 w-full rounded bg-vn-ocean/40">
      <Canvas dpr={[1, 1.5]} camera={{ position: [0, 0.5, 1.9], fov: 40 }}>
        <ambientLight intensity={1.1} />
        <directionalLight position={[3, 4, 2]} intensity={2} />
        <directionalLight position={[-3, 2, -2]} intensity={1} />
        <Suspense fallback={null}>
          <Model url={url} />
        </Suspense>
        <OrbitControls enablePan={false} enableZoom={false} autoRotate autoRotateSpeed={1.5} />
      </Canvas>
    </div>
  );
}
