"""Điểm vùng đảo Trường Sa từ HDX admin1 (mã XSI, FAO/DSMGI Việt Nam) -> trường features của src/data/geo/spratly.json.
Mỗi đa giác trong gói là một vùng đảo; lấy tâm đa giác làm điểm. Gói CHỈ có 12 đa giác, chưa có tên đảo và chắc chắn chưa đầy đủ.
Dùng: python3 build_spratly_points.py [RAW_DIR]
"""
import json, sys
from pathlib import Path
from shapely.geometry import shape

RAW = Path(sys.argv[1] if len(sys.argv) > 1 else "raw")
OUT = Path(__file__).resolve().parents[2] / "src/data/geo/spratly.json"

xsi = next(f for f in json.load(open(RAW / "hdx/vnm_admin1.geojson"))["features"] if f["properties"]["adm1_pcode"] == "XSI")
polys = sorted(shape(xsi["geometry"]).geoms, key=lambda p: (p.centroid.x, p.centroid.y))
data = json.load(open(OUT))
data["features"] = [
    {"id": f"truong-sa-hdx-{i:02d}", "nameVi": "Vùng đảo (chưa có tên trong nguồn)", "lng": round(p.centroid.x, 4), "lat": round(p.centroid.y, 4),
     "areaKm2": round(p.area * 111.32 * 111.32 * 0.98, 2), "status": "UNVERIFIED"}  # một nguồn, chưa đối chiếu; diện tích xấp xỉ ở khoảng 10°B
    for i, p in enumerate(polys, 1)
]
data["pointsSource"] = {
    "name": "HDX – Viet Nam Subnational Administrative Boundaries, lớp admin1, mã XSI (FAO/DSMGI Việt Nam, CC BY-IGO)",
    "url": "https://data.humdata.org/dataset/cod-ab-vnm",
    "accessed": "2026-12-22",
}
data["pointsNote"] = f"{len(polys)} vùng đảo có trong gói HDX. Gói không đầy đủ (Trường Sa có nhiều đảo, đá, bãi hơn) và không có tên đảo. Vị trí là tâm đa giác, không phải tọa độ chính thức từng đảo."
json.dump(data, open(OUT, "w"), ensure_ascii=False, indent=2)
open(OUT, "a").write("\n")
print(f"{len(polys)} điểm -> {OUT}")
