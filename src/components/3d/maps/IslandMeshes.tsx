"use client";
import { useEffect, useState } from "react";
import * as THREE from "three";
import { lngLatToXZ } from "./VietnamMap";

// Đa giác đảo lấy từ gói HDX (không vẽ tay, không làm mượt). Mỗi đảo chỉ ~1 km² nên được PHÓNG TO quanh tâm của nó
// để nhìn thấy ở tỉ lệ cả nước; kích thước hiển thị KHÔNG đúng tỉ lệ thật. Gói HDX chỉ có 7–17 đỉnh mỗi đảo nên hình còn thô.
// Phần "nét" chỉ là dựng hình: vùng nước nông, bờ cát, mảng xanh ở giữa, viền sáng.
const EXAGGERATION = 24;
const HEIGHT = 0.03;
const SHALLOW = 1.7; // vùng nước nông rộng gấp bấy nhiêu lần hình đảo
const INNER = 0.62; // mảng xanh ở giữa

type Ring = [number, number][];
interface IslandFeature {
  properties: { id: string };
  geometry: { type: "Polygon" | "MultiPolygon"; coordinates: Ring[] | Ring[][] };
}
interface Island {
  halo: THREE.BufferGeometry;
  body: THREE.BufferGeometry;
  top: THREE.BufferGeometry;
  outline: THREE.BufferGeometry;
}

function build(f: IslandFeature): Island[] {
  const polys = (f.geometry.type === "Polygon" ? [f.geometry.coordinates] : f.geometry.coordinates) as Ring[][];
  return polys.map((rings) => {
    const outer = rings[0];
    const cx = outer.reduce((s, p) => s + p[0], 0) / outer.length;
    const cy = outer.reduce((s, p) => s + p[1], 0) / outer.length;
    const pts = (k: number) =>
      outer.map((p) => {
        const { x, z } = lngLatToXZ(cx + (p[0] - cx) * EXAGGERATION * k, cy + (p[1] - cy) * EXAGGERATION * k);
        return new THREE.Vector2(x, -z); // sau rotateX(-90°) thì y của hình dạng -> -z thế giới
      });
    const flat = (g: THREE.BufferGeometry) => g.rotateX(-Math.PI / 2);
    const bevel = { depth: HEIGHT, bevelEnabled: true, bevelSize: 0.004, bevelThickness: 0.006, bevelSegments: 2 };
    const halo = flat(new THREE.ShapeGeometry(new THREE.Shape(pts(SHALLOW))));
    const body = flat(new THREE.ExtrudeGeometry(new THREE.Shape(pts(1)), bevel));
    const top = flat(new THREE.ExtrudeGeometry(new THREE.Shape(pts(INNER)), { depth: HEIGHT + 0.012, bevelEnabled: false }));
    const line = pts(1).map((v) => new THREE.Vector3(v.x, HEIGHT + 0.008, -v.y));
    const outline = new THREE.BufferGeometry().setFromPoints(line);
    return { halo, body, top, outline };
  });
}

export default function IslandMeshes() {
  const [islands, setIslands] = useState<Island[]>([]);
  useEffect(() => {
    let off = false;
    fetch("/assets/data/vn-islands.geojson")
      .then((r) => r.json())
      .then((d: { features: IslandFeature[] }) => !off && setIslands(d.features.flatMap(build)))
      .catch(() => undefined); // thiếu tệp thì không vẽ đảo, bản đồ vẫn chạy
    return () => {
      off = true;
    };
  }, []);
  return (
    <group>
      {islands.map((isl, i) => (
        <group key={i}>
          <mesh geometry={isl.halo} position={[0, -0.005, 0]}>
            <meshBasicMaterial color="#49c2bd" transparent opacity={0.5} depthWrite={false} />
          </mesh>
          <mesh geometry={isl.body} position={[0, 0.002, 0]}>
            <meshStandardMaterial color="#f0dfa0" emissive="#8a7a3a" emissiveIntensity={0.45} roughness={0.9} />
          </mesh>
          <mesh geometry={isl.top} position={[0, 0.002, 0]}>
            <meshStandardMaterial color="#5fae57" emissive="#2f6b2a" emissiveIntensity={0.4} roughness={0.9} />
          </mesh>
          <lineLoop geometry={isl.outline}>
            <lineBasicMaterial color="#fff6d6" />
          </lineLoop>
        </group>
      ))}
    </group>
  );
}
