"""TP. Hồ Chí Minh sau sắp xếp đơn vị hành chính (Nghị quyết 202/2025/QH15): ranh giới, đơn vị cấp xã và địa hình.
Nguồn: HDX admin1 (TP. Hồ Chí Minh, mã VNM.032, cập nhật 18/12/2026) và admin2 (các đơn vị có adm1_name = TP. Hồ Chí Minh),
       Copernicus DEM GLO-90. Không vẽ tay: mọi hình dạng lấy từ dữ liệu.
Ra: public/assets/data/hcm-units.geojson (đơn vị cấp xã, đơn giản hóa chung để biên khớp nhau),
    public/assets/data/hcm-terrain.png + hcm-terrain.json (R=G=B = độ cao/700 m*255, A = mặt nạ trong ranh giới thành phố).
Dùng: python3 build_hcm.py [RAW_DIR] [OUT_DIR]   (RAW_DIR có hdx/*.geojson và dem/*.tif; chạy fetch_raw.sh trước)
"""
import glob, json, re, sys
from pathlib import Path
import numpy as np, rasterio, shapely
from rasterio.features import rasterize
from rasterio.transform import from_origin
from shapely.geometry import shape, mapping, MultiPolygon
from shapely.ops import unary_union
from PIL import Image

RAW = Path(sys.argv[1] if len(sys.argv) > 1 else "raw")
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parents[2] / "public/assets/data")
NAME = "TP. Hồ Chí Minh"
ELEV_MAX = 700  # m; cao nhất trong thành phố theo DEM nhỏ hơn mức này (script dừng nếu vượt)

a1 = [f for f in json.load(open(RAW / "hdx/vnm_admin1.geojson"))["features"] if f["properties"]["adm1_name"] == NAME]
assert len(a1) == 1, "không tìm thấy đúng một đơn vị TP. Hồ Chí Minh ở admin1"
city = shape(a1[0]["geometry"])
units = [f for f in json.load(open(RAW / "hdx/vnm_admin2.geojson"))["features"] if f["properties"]["adm1_name"] == NAME]
print(f"admin1: {a1[0]['properties']['area_sqkm']:.1f} km2, cập nhật {a1[0]['properties']['updated']}; admin2: {len(units)} đơn vị")
names = [f["properties"]["adm2_name"] for f in units]
assert len(set(names)) == len(names), "tên đơn vị cấp xã trùng nhau"
diff = shape(a1[0]["geometry"]).symmetric_difference(unary_union([shape(f["geometry"]).buffer(0) for f in units])).area
print(f"lệch diện tích admin1 vs hợp admin2: {diff:.6f} độ²")

geoms = [shape(f["geometry"]).buffer(0) for f in units]
geoms = [MultiPolygon([p for p in (g.geoms if hasattr(g, "geoms") else [g]) if p.area >= 0.00002]) for g in geoms]
geoms = list(shapely.coverage_simplify(geoms, 0.0006))


def rnd(c):
    return [rnd(x) for x in c] if isinstance(c[0], list) else [round(c[0], 5), round(c[1], 5)]


OUT.mkdir(parents=True, exist_ok=True)
fc = {"type": "FeatureCollection", "features": [
    {"type": "Feature", "properties": {"name": f["properties"]["adm2_name"], "pcode": f["properties"]["adm2_pcode"]},
     "geometry": {"type": "MultiPolygon" if isinstance(g, MultiPolygon) else "Polygon", "coordinates": rnd(json.loads(json.dumps(mapping(g)["coordinates"])))}}
    for f, g in zip(units, geoms) if not g.is_empty]}
json.dump(fc, open(OUT / "hcm-units.geojson", "w"), separators=(",", ":"), ensure_ascii=False)
print(f"{len(fc['features'])} đơn vị -> hcm-units.geojson")

# Địa hình: ghép các ô DEM phủ khung bao, trung bình khối 8x8 (150 px/độ).
F = 8
B = 1200 // F
minx, miny, maxx, maxy = city.bounds
W0, N0 = int(np.floor(minx)), int(np.ceil(maxy))
nx, ny = (int(np.ceil(maxx)) - W0) * B, (N0 - int(np.floor(miny))) * B
dem = np.zeros((ny, nx), dtype="float32")
for f in glob.glob(str(RAW / "dem/Copernicus*.tif")):
    la, lo = map(int, re.search(r"N(\d+)_00_E(\d+)_00", f).groups())
    if not (N0 - ny // B <= la < N0 and W0 <= lo < W0 + nx // B):
        continue
    a = rasterio.open(f).read(1).astype("float32")
    dem[(N0 - la - 1) * B:(N0 - la) * B, (lo - W0) * B:(lo - W0 + 1) * B] = a.reshape(B, F, B, F).mean(axis=(1, 3))
res = 1.0 / B
mask = rasterize([(city.buffer(0.004), 1)], out_shape=dem.shape, transform=from_origin(W0, N0, res, res), fill=0, dtype="uint8")
ys, xs = np.where(mask > 0)
r0, r1, c0, c1 = ys.min() - 1, ys.max() + 2, xs.min() - 1, xs.max() + 2
dem, mask = dem[r0:r1, c0:c1], mask[r0:r1, c0:c1]
top = float(dem[mask > 0].max())
assert top < ELEV_MAX, f"độ cao {top} m vượt ELEV_MAX"
el = np.clip(dem, 0, ELEV_MAX) / ELEV_MAX * 255
Image.fromarray(np.dstack([el, el, el, mask * 255]).astype("uint8"), "RGBA").save(OUT / "hcm-terrain.png", optimize=True)
json.dump({"bounds": {"west": round(W0 + c0 * res, 5), "north": round(N0 - r0 * res, 5)}, "resolutionDeg": res,
           "width": dem.shape[1], "height": dem.shape[0], "elevationMaxM": ELEV_MAX,
           "encoding": f"R=G=B=elevation/{ELEV_MAX}*255, A=land mask (trong ranh giới TP. Hồ Chí Minh)",
           "source": "Copernicus DEM GLO-90 (block-average x8), mask: HDX admin1 TP. Hồ Chí Minh"},
          open(OUT / "hcm-terrain.json", "w"), indent=2, ensure_ascii=False)
print(f"địa hình {dem.shape[1]}x{dem.shape[0]}, độ cao tối đa {top:.0f} m; bbox thành phố {city.bounds}")
