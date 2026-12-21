"""Địa hình: Copernicus DEM GLO-90 + mặt nạ đất liền -> vn-terrain.png / vn-terrain.json.
Mỗi ô 1° (1200x1200 px) được lấy trung bình khối 40x40 -> 30 px/độ. Kênh R=G=B = độ cao/3200*255, A = mặt nạ đất liền.
Cần chạy build_mainland.py trước (đọc vn-mainland.geojson trong OUT_DIR).
Dùng: python3 build_terrain.py [RAW_DIR] [OUT_DIR]
"""
import glob, json, re, sys
from pathlib import Path
import numpy as np, rasterio
from rasterio.features import rasterize
from rasterio.transform import from_origin
from shapely.geometry import shape
from PIL import Image

RAW = Path(sys.argv[1] if len(sys.argv) > 1 else "raw")
OUT = Path(sys.argv[2] if len(sys.argv) > 2 else Path(__file__).resolve().parents[2] / "public/assets/data")
F = 40
B = 1200 // F
res = 1.0 / B
W0, N0 = 102, 24
nx, ny = 8 * B, 16 * B

dem = np.zeros((ny, nx), dtype="float32")
tiles = sorted(glob.glob(str(RAW / "dem/Copernicus*.tif")))
assert tiles, "Không có ô DEM; chạy fetch_raw.sh trước"
for f in tiles:
    la, lo = map(int, re.search(r"N(\d+)_00_E(\d+)_00", f).groups())
    a = rasterio.open(f).read(1).astype("float32")
    assert a.shape == (1200, 1200), (f, a.shape)
    dem[(N0 - la - 1) * B:(N0 - la) * B, (lo - W0) * B:(lo - W0 + 1) * B] = a.reshape(B, F, B, F).mean(axis=(1, 3))

g = shape(json.load(open(OUT / "vn-mainland.geojson"))["features"][0]["geometry"])
mask = rasterize([(g.buffer(0.015), 1)], out_shape=dem.shape, transform=from_origin(W0, N0, res, res), fill=0, dtype="uint8")
ys, xs = np.where(mask > 0)
r0, r1, c0, c1 = ys.min() - 1, ys.max() + 2, xs.min() - 1, xs.max() + 2
dem, mask = dem[r0:r1, c0:c1], mask[r0:r1, c0:c1]
el = np.clip(dem, 0, 3200) / 3200 * 255
OUT.mkdir(parents=True, exist_ok=True)
Image.fromarray(np.dstack([el, el, el, mask * 255]).astype("uint8"), "RGBA").save(OUT / "vn-terrain.png", optimize=True)
json.dump({"bounds": {"west": round(W0 + c0 * res, 5), "north": round(N0 - r0 * res, 5)}, "resolutionDeg": res,
           "width": dem.shape[1], "height": dem.shape[0], "elevationMaxM": 3200,
           "encoding": "R=G=B=elevation/3200*255, A=land mask",
           "source": "Copernicus DEM GLO-90 (block-average x40), mask: HDX admin0"},
          open(OUT / "vn-terrain.json", "w"), indent=2)
print(f"{len(tiles)} ô DEM; độ cao tối đa trên đất liền {float(dem[mask > 0].max()):.0f} m -> {OUT}")
