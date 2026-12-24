"use client";
import { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import { useFrame, type ThreeEvent } from "@react-three/fiber";
import { LineSegments2 } from "three/examples/jsm/lines/LineSegments2.js";
import { LineSegmentsGeometry } from "three/examples/jsm/lines/LineSegmentsGeometry.js";
import { LineMaterial } from "three/examples/jsm/lines/LineMaterial.js";
import { useMapStore } from "@/store/useMapStore";
import { loadUnits, unitAt, type Unit as Province } from "@/lib/units";
import { CENTER, SCALE, TERRAIN_RES as RES, heightAt, lngLatToXZ } from "./CityMap";
import { brand, scene } from "@/lib/theme";

const STEP = 0.004; // độ; chia nhỏ cạnh để đường bám sát địa hình

// Lấy độ cao lớn nhất quanh điểm để đường không chìm vào lưới địa hình.
const topAt = (lng: number, lat: number) => {
  let h = 0;
  for (const dx of [-RES, 0, RES]) for (const dy of [-RES, 0, RES]) h = Math.max(h, heightAt(lng + dx, lat + dy));
  return h + 0.006;
};

function lines(list: Province[]) {
  const pts: number[] = [];
  for (const p of list) {
    for (const ring of p.rings) {
      for (let i = 0; i < ring.length - 1; i++) {
        const [x0, y0] = ring[i];
        const [x1, y1] = ring[i + 1];
        const n = Math.max(1, Math.ceil(Math.hypot(x1 - x0, y1 - y0) / STEP));
        for (let k = 0; k < n; k++) {
          for (const t of [k / n, (k + 1) / n]) {
            const lng = x0 + (x1 - x0) * t;
            const lat = y0 + (y1 - y0) * t;
            const { x, z } = lngLatToXZ(lng, lat);
            pts.push(x, topAt(lng, lat), z);
          }
        }
      }
    }
  }
  return pts;
}

// Cạnh chỉ thuộc một đơn vị = viền ngoài thành phố (các đơn vị dùng chung đỉnh sau khi đơn giản hóa chung, nên cạnh chung trùng khít).
function outline(list: Province[]) {
  const edges = new Map<string, [number[], number[], number]>();
  for (const p of list)
    for (const ring of p.rings)
      for (let i = 0; i < ring.length - 1; i++) {
        const a = ring[i], b = ring[i + 1];
        const k = `${a}|${b}`, kr = `${b}|${a}`;
        const hit = edges.get(kr) ?? edges.get(k);
        if (hit) hit[2]++;
        else edges.set(k, [a, b, 1]);
      }
  return [...edges.values()].filter((e) => e[2] === 1).map((e): Province => ({ name: "", rings: [[e[0], e[1]]], bbox: [0, 0, 0, 0] }));
}

// Đường dày theo pixel (đường WebGL thường luôn dày 1 px).
function Thick({ points, color, width, opacity = 1 }: { points: number[]; color: string; width: number; opacity?: number }) {
  const obj = useMemo(() => {
    const g = new LineSegmentsGeometry();
    g.setPositions(points);
    const m = new LineMaterial({ color, linewidth: width, transparent: opacity < 1, opacity });
    return new LineSegments2(g, m);
  }, [points, color, width, opacity]);
  useFrame(({ size }) => (obj.material as LineMaterial).resolution.set(size.width, size.height));
  return <primitive object={obj} />;
}

// Dò tia từ con trỏ xuống địa hình để biết đang trỏ vào tỉnh nào.
function pickProvince(list: Province[], ray: THREE.Ray) {
  const p = new THREE.Vector3();
  for (let t = 0; t < 60; t += 0.01) {
    ray.at(t, p);
    const lng = p.x / SCALE + CENTER.lng;
    const lat = CENTER.lat - p.z / SCALE;
    if (p.y <= heightAt(lng, lat)) return unitAt(list, lng, lat);
  }
  return null;
}

export default function ProvinceBorders({ ready, interactive }: { ready: boolean; interactive: boolean }) {
  const [list, setList] = useState<Province[]>([]);
  const current = useMapStore((s) => s.province);
  const setProvince = useMapStore((s) => s.setProvince);

  useEffect(() => {
    if (ready) loadUnits().then(setList).catch(() => setList([]));
  }, [ready]);

  const all = useMemo(() => (list.length ? lines(list) : null), [list]);
  const edge = useMemo(() => (list.length ? lines(outline(list)) : null), [list]);
  const one = useMemo(() => {
    const p = list.find((x) => x.name === current);
    return p ? lines([p]) : null;
  }, [list, current]);

  if (!all) return null;
  const move = (e: ThreeEvent<PointerEvent | MouseEvent>) => setProvince(pickProvince(list, e.ray));
  return (
    <group>
      <Thick points={all} color={scene.border} width={1.4} opacity={0.9} />
      {edge && <Thick points={edge} color={scene.borderHighlight} width={3.5} />}
      {one && <Thick points={one} color={brand.gold} width={3} />}
      {interactive && (
        // Mặt phẳng vô hình chỉ để nhận sự kiện con trỏ; việc xác định tỉnh dùng tia dò độ cao ở trên.
        <mesh rotation={[-Math.PI / 2, 0, 0]} visible={false} onPointerMove={move} onClick={move} onPointerOut={() => setProvince(null)}>
          <planeGeometry args={[80, 80]} />
        </mesh>
      )}
    </group>
  );
}
