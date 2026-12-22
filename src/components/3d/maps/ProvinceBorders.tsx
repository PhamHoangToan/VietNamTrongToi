"use client";
import { useEffect, useMemo, useState } from "react";
import * as THREE from "three";
import type { ThreeEvent } from "@react-three/fiber";
import { useMapStore } from "@/store/useMapStore";
import { loadProvinces, provinceAt, type Province } from "@/lib/provinces";
import { heightAt, lngLatToXZ } from "./VietnamMap";

const SCALE = 0.35;
const STEP = 0.02; // độ; chia nhỏ cạnh để đường bám sát địa hình
const RES = 1 / 30;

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
  const g = new THREE.BufferGeometry();
  g.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
  return g;
}

// Dò tia từ con trỏ xuống địa hình để biết đang trỏ vào tỉnh nào.
function pickProvince(list: Province[], ray: THREE.Ray) {
  const p = new THREE.Vector3();
  for (let t = 0; t < 60; t += 0.02) {
    ray.at(t, p);
    const lng = p.x / SCALE + 106;
    const lat = 16 - p.z / SCALE;
    if (p.y <= heightAt(lng, lat)) return provinceAt(list, lng, lat);
  }
  return null;
}

export default function ProvinceBorders({ ready, interactive }: { ready: boolean; interactive: boolean }) {
  const [list, setList] = useState<Province[]>([]);
  const current = useMapStore((s) => s.province);
  const setProvince = useMapStore((s) => s.setProvince);

  useEffect(() => {
    if (ready) loadProvinces().then(setList).catch(() => setList([]));
  }, [ready]);

  const all = useMemo(() => (list.length ? lines(list) : null), [list]);
  const one = useMemo(() => {
    const p = list.find((x) => x.name === current);
    return p ? lines([p]) : null;
  }, [list, current]);

  if (!all) return null;
  const move = (e: ThreeEvent<PointerEvent | MouseEvent>) => setProvince(pickProvince(list, e.ray));
  return (
    <group>
      <lineSegments geometry={all}>
        <lineBasicMaterial color="#f7ebd3" transparent opacity={0.75} />
      </lineSegments>
      {one && (
        <lineSegments geometry={one}>
          <lineBasicMaterial color="#f4b942" />
        </lineSegments>
      )}
      {interactive && (
        // Mặt phẳng vô hình chỉ để nhận sự kiện con trỏ; việc xác định tỉnh dùng tia dò độ cao ở trên.
        <mesh rotation={[-Math.PI / 2, 0, 0]} visible={false} onPointerMove={move} onClick={move} onPointerOut={() => setProvince(null)}>
          <planeGeometry args={[80, 80]} />
        </mesh>
      )}
    </group>
  );
}
