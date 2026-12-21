"""Ranh giới đất liền: HDX admin0 -> public/assets/data/vn-mainland.geojson.
Giữ polygon diện tích >= 0.0004 độ² (~4.5 km²), đơn giản hóa 0.004 độ, làm tròn 4 chữ số.
Dùng: python3 build_mainland.py [RAW_DIR] [OUT_DIR]
"""
import json, sys
from pathlib import Path
from shapely.geometry import shape, mapping, MultiPolygon

RAW = Path(sys.argv[1] if len(sys.argv) > 1 else "raw")
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parents[2] / "public/assets/data")

a0 = json.load(open(RAW / "hdx/vnm_admin0.geojson"))
feat = next(x for x in a0["features"] if x["properties"]["adm0_pcode"] == "VNM")
polys = sorted(shape(feat["geometry"]).geoms, key=lambda p: -p.area)
keep = [p for p in polys if p.area >= 0.0004]
geom = MultiPolygon(keep).simplify(0.004, preserve_topology=True)


def rnd(c):
    return [rnd(x) for x in c] if isinstance(c[0], list) else [round(c[0], 4), round(c[1], 4)]


out = {"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {
    "layer": "vn-mainland",
    "source": "HDX cod-ab-vnm admin0 (FAO/Vietnam DSMGI), CC BY-IGO",
    "processing": "loc polygon dien tich >= ~4.5 km2, don gian hoa 0.004 do"},
    "geometry": {"type": "MultiPolygon", "coordinates": rnd(json.loads(json.dumps(mapping(geom)["coordinates"])))}}]}
OUT.mkdir(parents=True, exist_ok=True)
json.dump(out, open(OUT / "vn-mainland.geojson", "w"), separators=(",", ":"), ensure_ascii=False)
print(f"giữ {len(keep)}/{len(polys)} polygon -> {OUT/'vn-mainland.geojson'}")
