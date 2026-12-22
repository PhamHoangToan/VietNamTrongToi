"""Ranh giới 34 tỉnh, thành phố hiện hành: HDX admin1 (FAO/DSMGI Việt Nam) -> public/assets/data/vn-provinces.geojson.
Tên 34 đơn vị được đối chiếu với Nghị quyết 202/2025/QH15 (daibieunhandan.vn, 17/06/2025); script dừng nếu khác.
Giữ polygon >= 0.0004 độ² (~4.5 km²), đơn giản hóa 0.004 độ có giữ biên chung giữa các tỉnh.
Dùng: python3 build_provinces.py [RAW_DIR] [OUT_DIR]
"""
import json, sys
from pathlib import Path
import shapely
from shapely.geometry import shape, mapping, MultiPolygon, Polygon

RAW = Path(sys.argv[1] if len(sys.argv) > 1 else "raw")
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parents[2] / "public/assets/data")

# 11 đơn vị không sáp nhập + 23 đơn vị hình thành sau sắp xếp (Nghị quyết 202/2025/QH15).
EXPECTED = {
    "Cao Bằng", "Điện Biên", "Hà Tĩnh", "Lai Châu", "Lạng Sơn", "Nghệ An", "Quảng Ninh", "Thanh Hóa", "Sơn La", "Hà Nội", "Huế",
    "Tuyên Quang", "Lào Cai", "Thái Nguyên", "Phú Thọ", "Bắc Ninh", "Hưng Yên", "Hải Phòng", "Ninh Bình", "Quảng Trị", "Đà Nẵng",
    "Quảng Ngãi", "Gia Lai", "Khánh Hòa", "Lâm Đồng", "Đắk Lắk", "TP. Hồ Chí Minh", "Đồng Nai", "Tây Ninh", "Cần Thơ", "Vĩnh Long",
    "Đồng Tháp", "Cà Mau", "An Giang",
}

feats = [f for f in json.load(open(RAW / "hdx/vnm_admin1.geojson"))["features"] if f["properties"]["adm1_pcode"].startswith("VNM.")]
names = {f["properties"]["adm1_name"] for f in feats}
assert names == EXPECTED, (sorted(names - EXPECTED), sorted(EXPECTED - names))

geoms = []
for f in feats:
    g = shape(f["geometry"])
    polys = [p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.area >= 0.0004]
    geoms.append(MultiPolygon(polys))
geoms = list(shapely.coverage_simplify(geoms, 0.004))  # đơn giản hóa chung để biên giữa hai tỉnh khớp nhau


def rnd(c):
    return [rnd(x) for x in c] if isinstance(c[0], list) else [round(c[0], 4), round(c[1], 4)]


out = {"type": "FeatureCollection", "features": [
    {"type": "Feature", "properties": {"name": f["properties"]["adm1_name"], "pcode": f["properties"]["adm1_pcode"]},
     "geometry": {"type": "MultiPolygon" if isinstance(g, MultiPolygon) else "Polygon",
                  "coordinates": rnd(json.loads(json.dumps(mapping(g)["coordinates"])))}}
    for f, g in zip(feats, geoms) if not g.is_empty]}
assert len(out["features"]) == 34
OUT.mkdir(parents=True, exist_ok=True)
json.dump(out, open(OUT / "vn-provinces.geojson", "w"), separators=(",", ":"), ensure_ascii=False)
print(f"34 tỉnh, thành -> {OUT/'vn-provinces.geojson'}")
