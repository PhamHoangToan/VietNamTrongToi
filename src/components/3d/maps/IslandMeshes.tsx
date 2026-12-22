"use client";
import { useEffect, useState } from "react";
import * as THREE from "three";
import { lngLatToXZ } from "./VietnamMap";

// Đa giác đảo lấy từ gói HDX (không vẽ tay). Mỗi đảo chỉ ~1 km² nên được PHÓNG TO quanh tâm của nó
// để nhìn thấy ở tỉ lệ cả nước; kích thước hiển thị KHÔNG đúng tỉ lệ thật.
const EXAGGERATION = 24;
const HEIGHT = 0.03;

type Ring = [number, number][];
interface IslandFeature {
  properties: { id: string };
  geometry: { type: "Polygon" | "MultiPolygon"; coordinates: Ring[] | Ring[][] };
}

function build(f: IslandFeature) {
  const polys = (f.geometry.type === "Polygon" ? [f.geometry.coordinates] : f.geometry.coordinates) as Ring[][];
  const geos: THREE.BufferGeometry[] = [];
  for (const rings of polys) {
    const outer = rings[0];
    const cx = outer.reduce((s, p) => s + p[0], 0) / outer.length;
    const cy = outer.reduce((s, p) => s + p[1], 0) / outer.length;
    const toXY = (p: [number, number]) => {
      const { x, z } = lngLatToXZ(cx + (p[0] - cx) * EXAGGERATION, cy + (p[1] - cy) * EXAGGERATION);
      return new THREE.Vector2(x, -z); // sau rotateX(-90°) thì y của hình dạng -> -z thế giới
    };
    const shape = new THREE.Shape(outer.map(toXY));
    shape.holes = rings.slice(1).map((r) => new THREE.Path(r.map(toXY)));
    const g = new THREE.ExtrudeGeometry(shape, { depth: HEIGHT, bevelEnabled: false });
    g.rotateX(-Math.PI / 2);
    geos.push(g);
  }
  return geos;
}

export default function IslandMeshes() {
  const [geos, setGeos] = useState<THREE.BufferGeometry[]>([]);
  useEffect(() => {
    let off = false;
    fetch("/assets/data/vn-islands.geojson")
      .then((r) => r.json())
      .then((d: { features: IslandFeature[] }) => !off && setGeos(d.features.flatMap(build)))
      .catch(() => undefined); // thiếu tệp thì không vẽ đảo, bản đồ vẫn chạy
    return () => {
      off = true;
    };
  }, []);
  return (
    <group>
      {geos.map((g, i) => (
        <mesh key={i} geometry={g} position={[0, 0.002, 0]}>
          <meshStandardMaterial color="#e8d28a" emissive="#8a7a3a" emissiveIntensity={0.5} roughness={0.9} />
        </mesh>
      ))}
    </group>
  );
}
