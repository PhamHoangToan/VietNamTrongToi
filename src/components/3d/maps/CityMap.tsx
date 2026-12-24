"use client";
import { useEffect, useState } from "react";
import * as THREE from "three";
import { scene } from "@/lib/theme";

// Địa hình TP. Hồ Chí Minh (sau sáp nhập) dựng từ Copernicus DEM GLO-90 (xem public/assets/data/hcm-terrain.json)
// và mặt nạ là ranh giới thành phố từ HDX admin1. Không có hình dạng tự vẽ. Nếu thiếu file, chỉ báo thiếu dữ liệu.
const TERRAIN_PNG = "/assets/data/hcm-terrain.png";
const TERRAIN_META = "/assets/data/hcm-terrain.json";

// Vị trí độ cao chuẩn hoá (0–1) của từng màu trong scene.terrain.
const TERRAIN_STOPS = [0, 0.1, 0.3, 0.6, 1].map((t, i) => [t, scene.terrain[i]] as const);

export const CENTER = { lng: 106.95, lat: 10.07 };
export const SCALE = 3; // đơn vị scene trên mỗi độ
export const TERRAIN_RES = 1 / 150; // độ mỗi ô địa hình (khớp build_hcm.py)
const HEIGHT_EXAGGERATION = 0.2; // độ cao tối đa (700 m) -> 0.2 đơn vị; đã phóng đại ~14 lần để nhìn thấy đồi núi

export const lngLatToXZ = (lng: number, lat: number) => ({
  x: (lng - CENTER.lng) * SCALE,
  z: -(lat - CENTER.lat) * SCALE,
});

let sampler: { px: Uint8ClampedArray; w: number; h: number; west: number; north: number; res: number } | null = null;

/** Độ cao hiển thị (đơn vị scene) tại tọa độ; 0 nếu chưa nạp địa hình hoặc ngoài vùng. */
export function heightAt(lng: number, lat: number) {
  if (!sampler) return 0;
  const i = Math.floor((lng - sampler.west) / sampler.res);
  const j = Math.floor((sampler.north - lat) / sampler.res);
  if (i < 0 || j < 0 || i >= sampler.w || j >= sampler.h) return 0;
  return (sampler.px[(j * sampler.w + i) * 4] / 255) * HEIGHT_EXAGGERATION;
}

interface Meta {
  bounds: { west: number; north: number };
  resolutionDeg: number;
  width: number;
  height: number;
  elevationMaxM: number;
}

const loadImage = (src: string) =>
  new Promise<HTMLImageElement>((res, rej) => {
    const img = new Image();
    img.onload = () => res(img);
    img.onerror = rej;
    img.src = src;
  });

const lerpColor = (stops: [number, THREE.Color][], t: number) => {
  for (let i = 1; i < stops.length; i++) {
    if (t <= stops[i][0]) {
      const [t0, c0] = stops[i - 1];
      const [t1, c1] = stops[i];
      return c0.clone().lerp(c1, (t - t0) / (t1 - t0));
    }
  }
  return stops[stops.length - 1][1].clone();
};

async function buildTerrain(): Promise<THREE.BufferGeometry> {
  const [meta, img]: [Meta, HTMLImageElement] = await Promise.all([
    fetch(TERRAIN_META).then((r) => (r.ok ? r.json() : Promise.reject(new Error("meta")))),
    loadImage(TERRAIN_PNG),
  ]);
  const { width: w, height: h } = meta;
  const canvas = document.createElement("canvas");
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext("2d", { willReadFrequently: true })!;
  ctx.drawImage(img, 0, 0);
  const px = ctx.getImageData(0, 0, w, h).data;
  sampler = { px, w, h, west: meta.bounds.west, north: meta.bounds.north, res: meta.resolutionDeg };

  const stops = TERRAIN_STOPS.map(([t, hex]): [number, THREE.Color] => [t, new THREE.Color(hex)]);

  const pos = new Float32Array(w * h * 3);
  const col = new Float32Array(w * h * 3);
  for (let j = 0; j < h; j++) {
    for (let i = 0; i < w; i++) {
      const k = j * w + i;
      const e = px[k * 4] / 255;
      const lng = meta.bounds.west + (i + 0.5) * meta.resolutionDeg;
      const lat = meta.bounds.north - (j + 0.5) * meta.resolutionDeg;
      const { x, z } = lngLatToXZ(lng, lat);
      pos.set([x, e * HEIGHT_EXAGGERATION, z], k * 3);
      lerpColor(stops, e).toArray(col, k * 3);
    }
  }
  const idx: number[] = [];
  const land = (i: number, j: number) => px[(j * w + i) * 4 + 3] > 127;
  for (let j = 0; j < h - 1; j++) {
    for (let i = 0; i < w - 1; i++) {
      if (!(land(i, j) || land(i + 1, j) || land(i, j + 1) || land(i + 1, j + 1))) continue;
      const a = j * w + i, b = a + 1, c = a + w, d = c + 1;
      idx.push(a, c, b, b, c, d);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  geo.setAttribute("color", new THREE.BufferAttribute(col, 3));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return geo;
}

export default function CityMap({ onStatus }: { onStatus?: (s: "loading" | "ready" | "missing") => void }) {
  const [geometry, setGeometry] = useState<THREE.BufferGeometry | null>(null);

  useEffect(() => {
    let cancelled = false;
    onStatus?.("loading");
    buildTerrain()
      .then((g) => {
        if (cancelled) return;
        setGeometry(g);
        onStatus?.("ready");
      })
      .catch(() => !cancelled && onStatus?.("missing"));
    return () => {
      cancelled = true;
    };
  }, [onStatus]);

  if (!geometry) return null;
  return (
    <mesh geometry={geometry}>
      <meshStandardMaterial vertexColors roughness={0.95} />
    </mesh>
  );
}
