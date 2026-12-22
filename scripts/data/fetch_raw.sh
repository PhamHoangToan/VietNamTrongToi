#!/usr/bin/env bash
# Tải dữ liệu thô vào thư mục RAW (mặc định ./raw, đã nằm ngoài git). Cần curl, unzip.
# Nguồn và giấy phép: xem src/data/registry/data-sources.json (HDX/FAO CC BY-IGO; Copernicus DEM GLO-90).
set -euo pipefail
RAW="${1:-raw}"
mkdir -p "$RAW/hdx" "$RAW/dem"

# Ranh giới hành chính cấp 0 (HDX, FAO/DSMGI Việt Nam)
if [ ! -f "$RAW/hdx/vnm_admin0.geojson" ]; then
  curl -fL --max-time 600 -o "$RAW/hdx/vn.geojson.zip" \
    "https://data.humdata.org/dataset/3cb544a9-9d04-4f54-94e2-93230efd8ceb/resource/52e5c458-419a-4955-9c5e-5dbd8812d8b3/download/vnm_admin_boundaries.geojson.zip"
  unzip -o -q "$RAW/hdx/vn.geojson.zip" -d "$RAW/hdx"
fi

# Copernicus DEM GLO-90: ô 1°x1° phủ khung bao TP. Hồ Chí Minh, kinh độ 106–108, vĩ độ 8–12. Ô không tồn tại (biển) trả 404 và bị bỏ qua.
for lat in $(seq 8 11); do
  for lon in $(seq 106 107); do
    n=$(printf "Copernicus_DSM_COG_30_N%02d_00_E%03d_00_DEM" "$lat" "$lon")
    f="$RAW/dem/$n.tif"
    [ -f "$f" ] && continue
    curl -sfL --max-time 300 -o "$f" "https://copernicus-dem-90m.s3.amazonaws.com/$n/$n.tif" || rm -f "$f"
  done
done
echo "Xong: $(ls "$RAW"/dem/*.tif | wc -l) ô DEM"
