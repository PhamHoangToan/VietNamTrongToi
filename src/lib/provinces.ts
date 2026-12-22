// Ranh giới 34 tỉnh, thành phố hiện hành (HDX admin1, đối chiếu Nghị quyết 202/2025/QH15). Chỉ là ranh giới trên đất liền và đảo gần bờ.
export interface Province {
  name: string;
  rings: number[][][]; // vành ngoài của từng polygon: [lng, lat][]
  bbox: [number, number, number, number]; // minLng, minLat, maxLng, maxLat
}

let cache: Promise<Province[]> | null = null;

export function loadProvinces(): Promise<Province[]> {
  cache ??= fetch("/assets/data/vn-provinces.geojson")
    .then((r) => (r.ok ? r.json() : Promise.reject(new Error("provinces"))))
    .then((fc: { features: { properties: { name: string }; geometry: { type: string; coordinates: number[][][] | number[][][][] } }[] }) =>
      fc.features.map((f) => {
        const polys = (f.geometry.type === "Polygon" ? [f.geometry.coordinates] : f.geometry.coordinates) as number[][][][];
        const rings = polys.map((p) => p[0]);
        const pts = rings.flat();
        const lngs = pts.map((p) => p[0]);
        const lats = pts.map((p) => p[1]);
        return { name: f.properties.name, rings, bbox: [Math.min(...lngs), Math.min(...lats), Math.max(...lngs), Math.max(...lats)] as Province["bbox"] };
      }),
    );
  return cache;
}

function inRing(ring: number[][], lng: number, lat: number) {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [xi, yi] = ring[i];
    const [xj, yj] = ring[j];
    if (yi > lat !== yj > lat && lng < ((xj - xi) * (lat - yi)) / (yj - yi) + xi) inside = !inside;
  }
  return inside;
}

export function provinceAt(list: Province[], lng: number, lat: number) {
  return list.find((p) => lng >= p.bbox[0] && lng <= p.bbox[2] && lat >= p.bbox[1] && lat <= p.bbox[3] && p.rings.some((r) => inRing(r, lng, lat)))?.name ?? null;
}
