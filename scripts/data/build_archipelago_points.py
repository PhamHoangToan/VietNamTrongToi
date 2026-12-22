"""Điểm đảo/đá/bãi Hoàng Sa và Trường Sa -> src/data/geo/archipelago-points.json.
Nguồn: (1) 36 điểm chính thức của Cổng TTĐT Đà Nẵng (src/data/geo/paracel.json, giữ nguyên);
       (2) OpenStreetMap (ODbL) qua Overpass: đối tượng có tên trong khung bao từng quần đảo.
Quy tắc (ghi trong đầu ra): bỏ trùng (<0.5 km); bỏ điểm OSM Hoàng Sa nằm cách điểm chính thức <5 km (đã có);
bỏ đảo ven bờ Sabah (Malaysia) và Palawan (Philippines) tuy nằm trong khung bao nhưng không thuộc quần đảo.
Mọi điểm lấy từ OSM đều UNVERIFIED (chưa đối chiếu nguồn chính thức), không khẳng định đầy đủ.
Dùng: python3 build_archipelago_points.py [RAW_DIR]
"""
import json, math, sys
from pathlib import Path

RAW = Path(sys.argv[1] if len(sys.argv) > 1 else "raw")
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "src/data/geo/archipelago-points.json"

def km(la1, lo1, la2, lo2):
    return math.hypot((la1 - la2) * 111, (lo1 - lo2) * 111 * math.cos(math.radians(la1)))

def load(name):
    out = []
    for e in json.load(open(RAW / f"{name}_osm.json"))["elements"]:
        t = e["tags"]; c = e.get("center") or e
        out.append({"lat": round(c["lat"], 4), "lng": round(c["lon"], 4), "vi": t.get("name:vi"), "en": t.get("name:en"),
                    "name": t.get("name"), "kind": t.get("place") or t.get("natural"), "osm": f"{e['type']}/{e['id']}"})
    return out

def dedupe(items):
    out = []
    for o in sorted(items, key=lambda o: (o["vi"] is None, o["osm"])):  # ưu tiên bản có tên tiếng Việt
        if not any(km(o["lat"], o["lng"], x["lat"], x["lng"]) < 0.5 for x in out):
            out.append(o)
    return out

def coastal(o):  # shortcut: hai hộp thô quanh Sabah và Palawan, đủ cho dữ liệu hiện có; đổi nếu khung bao đổi
    la, lo = o["lat"], o["lng"]
    return (6.2 <= la <= 7.7 and 116.2 <= lo <= 117.6) or (7.9 <= la <= 8.6 and 116.9 <= lo <= 117.5)

def rec(archipelago, i, o, status):
    label = o["vi"] or o["en"] or o["name"]
    return {"id": f"{archipelago}-osm-{i:03d}", "archipelago": archipelago, "nameVi": o["vi"], "nameOther": None if o["vi"] else label,
            "lat": o["lat"], "lng": o["lng"], "kind": o["kind"], "source": "osm", "osm": o["osm"], "status": status}

features = []
official = json.load(open(ROOT / "src/data/geo/paracel.json"))["features"]
for f in official:
    features.append({"id": f["id"], "archipelago": "paracel", "nameVi": f["nameVi"], "nameOther": None, "lat": f["lat"], "lng": f["lng"],
                     "kind": None, "source": "danang-portal", "osm": None, "status": f["status"]})
paracel = [o for o in dedupe(load("paracel")) if not any(km(o["lat"], o["lng"], f["lat"], f["lng"]) < 5 for f in official)]
features += [rec("paracel", i, o, "UNVERIFIED") for i, o in enumerate(paracel, 1)]
spratly = dedupe([o for o in load("spratly") if not coastal(o)])
features += [rec("spratly", i, o, "UNVERIFIED") for i, o in enumerate(spratly, 1)]

out = {
    "note": "Không khẳng định đầy đủ. Hoàng Sa: điểm chính thức (Cổng TTĐT Đà Nẵng) cộng điểm OSM chưa trùng. Trường Sa: chỉ từ OSM (chưa đối chiếu nguồn chính thức). Tên tiếng Việt lấy từ thẻ name:vi của OSM, có thể thiếu hoặc sai.",
    "sources": [
        {"name": "Cổng TTĐT TP Đà Nẵng – UBND huyện Hoàng Sa", "url": "https://cttdt.danangportal.gov.vn/vi/web/dng/w/ubnd-huyen-hoang-sa-i"},
        {"name": "OpenStreetMap contributors (ODbL 1.0)", "url": "https://www.openstreetmap.org/copyright", "accessed": "2026-12-22"},
    ],
    "features": features,
}
json.dump(out, open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
c = lambda a: sum(1 for f in features if f["archipelago"] == a)
v = lambda a: sum(1 for f in features if f["archipelago"] == a and f["nameVi"])
print(f"Hoàng Sa {c('paracel')} điểm ({v('paracel')} có tên Việt), Trường Sa {c('spratly')} ({v('spratly')} có tên Việt) -> {OUT} {OUT.stat().st_size} byte")
