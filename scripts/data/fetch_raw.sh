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

# Copernicus DEM GLO-90: ô 1°x1°, kinh độ 102–109, vĩ độ 8–23. Ô không tồn tại (biển) trả 404 và bị bỏ qua.
for lat in $(seq 8 23); do
  for lon in $(seq 102 109); do
    n=$(printf "Copernicus_DSM_COG_30_N%02d_00_E%03d_00_DEM" "$lat" "$lon")
    f="$RAW/dem/$n.tif"
    [ -f "$f" ] && continue
    curl -sfL --max-time 300 -o "$f" "https://copernicus-dem-90m.s3.amazonaws.com/$n/$n.tif" || rm -f "$f"
  done
done
# OpenStreetMap (ODbL) qua Overpass: đảo/đá/bãi có tên trong khung bao Hoàng Sa và Trường Sa (máy chủ công cộng hay quá tải: thử lại sau).
ovp() { # tên, s,w,n,e
  curl -fsS --max-time 170 https://overpass-api.de/api/interpreter -H "User-Agent: vntt-data-build/1.0" \
    --data-urlencode "data=[out:json][timeout:150];(nwr[\"place\"~\"^(island|islet)\$\"][name]($2);nwr[\"natural\"~\"^(reef|shoal|rock|bare_rock|sand|islet)\$\"][name]($2););out center tags;" -o "$RAW/$1_osm.json"
}
[ -s "$RAW/paracel_osm.json" ] || ovp paracel "15.6,110.9,17.3,113.1"
[ -s "$RAW/spratly_osm.json" ] || ovp spratly "6.3,111.4,12.1,117.5"
echo "Xong: $(ls "$RAW"/dem/*.tif | wc -l) ô DEM"
