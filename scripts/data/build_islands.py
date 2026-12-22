"""Đa giác đảo Hoàng Sa (XPI) và Trường Sa (XSI) từ HDX admin1 -> public/assets/data/vn-islands.geojson.
Giữ nguyên hình dạng trong gói, không vẽ tay, không đơn giản hóa. Gói HDX chỉ có 6 + 12 đa giác, không đầy đủ.
Dùng: python3 build_islands.py [RAW_DIR]
"""
import json, sys
from pathlib import Path
from shapely.geometry import shape, mapping

RAW = Path(sys.argv[1] if len(sys.argv) > 1 else "raw")
OUT = Path(__file__).resolve().parents[2] / "public/assets/data/vn-islands.geojson"
feats = []
for f in json.load(open(RAW / "hdx/vnm_admin1.geojson"))["features"]:
    code = f["properties"]["adm1_pcode"]
    if code not in ("XPI", "XSI"):
        continue
    for i, p in enumerate(sorted(shape(f["geometry"]).geoms, key=lambda g: (g.centroid.x, g.centroid.y)), 1):
        feats.append({"type": "Feature", "properties": {"archipelago": "paracel" if code == "XPI" else "spratly", "id": f"{code}-{i:02d}"},
                      "geometry": mapping(p)})
json.dump({"type": "FeatureCollection", "features": feats}, open(OUT, "w"), separators=(",", ":"))
print(len(feats), "đa giác ->", OUT, OUT.stat().st_size, "byte")
