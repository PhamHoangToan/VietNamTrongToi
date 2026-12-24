"use client";
import { useRef } from "react";
import { useFrame } from "@react-three/fiber";
import type { Group } from "three";
import { scene } from "@/lib/theme";

// Mây low-poly đơn giản (hình học nguyên thủy), không cần tải texture.
const CLOUDS = [
  [-6, 4, -3], [5, 5, -5], [8, 3.5, 2], [-8, 4.5, 3], [0, 6, -8],
] as const;

export default function Clouds() {
  const g = useRef<Group>(null);
  useFrame((_, dt) => {
    if (g.current) g.current.rotation.y += dt * 0.01;
  });
  return (
    <group ref={g}>
      {CLOUDS.map((p, i) => (
        <group key={i} position={[p[0], p[1], p[2]]}>
          {[0, 0.9, -0.9].map((dx, j) => (
            <mesh key={j} position={[dx, j === 0 ? 0.2 : 0, 0]}>
              <icosahedronGeometry args={[j === 0 ? 0.9 : 0.6, 1]} />
              <meshStandardMaterial color={scene.cloud} flatShading transparent opacity={0.85} />
            </mesh>
          ))}
        </group>
      ))}
    </group>
  );
}
