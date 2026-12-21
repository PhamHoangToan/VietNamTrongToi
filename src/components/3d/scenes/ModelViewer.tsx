"use client";
import { Canvas } from "@react-three/fiber";
import { Bounds, OrbitControls, useGLTF } from "@react-three/drei";
import { Suspense } from "react";

function Model({ url }: { url: string }) {
  const { scene } = useGLTF(url);
  return <primitive object={scene} />;
}

// Xem mô hình GLB: xoay bằng chuột hoặc cảm ứng, tự quay chậm.
export default function ModelViewer({ url, label }: { url: string; label: string }) {
  return (
    <div role="img" aria-label={label} className="h-56 w-full rounded bg-vn-ocean/40">
      <Canvas dpr={[1, 1.5]} camera={{ position: [0, 0.5, 1.6], fov: 40 }}>
        <ambientLight intensity={1.1} />
        <directionalLight position={[3, 4, 2]} intensity={2} />
        <directionalLight position={[-3, 2, -2]} intensity={1} />
        <Suspense fallback={null}>
          <Bounds fit observe margin={1.6}>
            <Model url={url} />
          </Bounds>
        </Suspense>
        <OrbitControls enablePan={false} enableZoom={false} autoRotate autoRotateSpeed={1.5} />
      </Canvas>
    </div>
  );
}
