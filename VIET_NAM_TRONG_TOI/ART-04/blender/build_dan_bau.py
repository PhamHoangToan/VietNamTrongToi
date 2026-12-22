"""ART-04 Đàn bầu hộp gỗ, phỏng theo hiện vật Bảo tàng Dân tộc học (references/ref3).
Chạy:  Blender -b --factory-startup --python blender/build_dan_bau.py [-- --no-render]
Đơn vị mét. X dọc thân (đầu nhỏ -X, đầu to +X), Z lên, mặt trước (khoá dây) -Y.
"""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX = os.path.join(ROOT_DIR, "textures")
EXP = os.path.join(ROOT_DIR, "exports")
os.makedirs(TEX, exist_ok=True)
os.makedirs(EXP, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------------------------------------------------------- kích thước
L = 1.10
X0, X1 = -L / 2, L / 2
SLANT = 0.028                      # đầu to vát: đáy dài hơn mặt
WALL, TOP_T, BOT_T = 0.009, 0.005, 0.006

def t_of(x): return min(max((x - X0) / L, 0), 1)
def half_w(x): return (0.095 + 0.030 * t_of(x)) / 2
def height(x): return 0.095 + 0.010 * t_of(x)
def top_z(x, y):                   # mặt đàn hơi vồng
    u = min(abs(y) / (half_w(x) - WALL), 1)
    return height(x) - 0.004 + 0.0025 * (1 - u * u)

# ---------------------------------------------------------------- texture
RNG = np.random.default_rng(4)

def vnoise(h, w, cy, cx):
    """value noise, cy x cx ô lưới"""
    g = RNG.random((cy + 2, cx + 2))
    y = np.linspace(0, cy, h, endpoint=False); x = np.linspace(0, cx, w, endpoint=False)
    iy, ix = y.astype(int), x.astype(int)
    fy, fx = y - iy, x - ix
    fy = (fy * fy * (3 - 2 * fy))[:, None]; fx = fx * fx * (3 - 2 * fx)
    a = g[iy][:, ix]; b = g[iy][:, ix + 1]; c = g[iy + 1][:, ix]; d = g[iy + 1][:, ix + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

def image(name, arr, data=False, fmt="JPEG"):
    h, w = arr.shape[:2]
    if arr.ndim == 2:
        arr = np.dstack([arr] * 3)
    rgba = np.ones((h, w, 4), np.float32); rgba[..., :3] = np.clip(arr, 0, 1)
    img = bpy.data.images.new(name, w, h, alpha=False)
    if data:
        img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = os.path.join(TEX, name + (".jpg" if fmt == "JPEG" else ".png"))
    img.file_format = fmt
    img.save()
    img.source = "FILE"; img.reload(); img.pack()
    return img

def wood(name, dark, light, rough, h=512, w=2048, rings=34, bump=1.0):
    """vân gỗ chạy theo U"""
    warp = vnoise(h, w, 5, 7) * 2.2 + vnoise(h, w, 12, 20) * 0.35
    v = np.linspace(0, 1, h, endpoint=False)[:, None]
    ring = 0.5 + 0.5 * np.sin((v * rings + warp * 3.0) * math.pi)
    line = ring ** 6
    fibre = vnoise(h, w, h // 2, 90)
    pore = (vnoise(h, w, h // 2, w // 6) > 0.80).astype(float)
    stain = vnoise(h, w, 4, 9) - 0.5
    k = np.clip(0.62 - 0.24 * line + 0.40 * (fibre - 0.5) - 0.16 * pore + 0.35 * stain, 0, 1)[..., None]
    col = np.array(dark) * (1 - k) + np.array(light) * k
    r = np.clip(rough + 0.12 * pore - 0.10 * stain + 0.06 * (fibre - 0.5), 0.05, 1)
    hgt = 0.6 * fibre - 0.8 * pore - 0.3 * line
    gy, gx = np.gradient(hgt)
    n = np.dstack([-gx * bump, -gy * bump, np.ones_like(hgt)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return (image(name + "_color", col),
            image(name + "_rough", r, data=True),
            image(name + "_normal", n * 0.5 + 0.5, data=True, fmt="PNG"))

def material(name, color=None, metal=0.0, rough=0.5, maps=None, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.25
    if color:
        b.inputs["Base Color"].default_value = (*color, 1)
    if maps:
        def tex(img):
            n = nt.nodes.new("ShaderNodeTexImage"); n.image = img; return n
        col, rgh, nor = maps
        if col: nt.links.new(tex(col).outputs["Color"], b.inputs["Base Color"])
        if rgh: nt.links.new(tex(rgh).outputs["Color"], b.inputs["Roughness"])
        if nor:
            nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.5
            nt.links.new(tex(nor).outputs["Color"], nm.inputs["Color"])
            nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m

M_top = material("Go_MatDan", maps=wood("go_mat_dan", (0.33, 0.205, 0.075), (0.66, 0.47, 0.22), 0.42), coat=0.15)
M_side = material("Go_ThanDan", maps=wood("go_than_dan", (0.20, 0.115, 0.035), (0.48, 0.31, 0.105), 0.36, rings=46), coat=0.25)
M_pale = material("Go_NguaDan", maps=wood("go_ngua_dan", (0.45, 0.31, 0.16), (0.73, 0.57, 0.35), 0.6, h=256, w=512, rings=14))
M_trim = material("Go_VienSam", maps=wood("go_vien_sam", (0.035, 0.018, 0.010), (0.15, 0.075, 0.035), 0.3, h=128, w=1024, rings=8), coat=0.2)
M_gourd = material("Go_BauDan", maps=wood("go_bau_dan", (0.14, 0.060, 0.030), (0.40, 0.20, 0.095), 0.52, h=512, w=1024, rings=20))

# cần đàn: gốc sẫm (sừng) chuyển sang ngà ở ngọn, U = 0 ở gốc
_u = np.linspace(0, 1, 1024)
_k = np.clip((_u - 0.50) / 0.30 + (vnoise(128, 1024, 6, 40) - 0.5) * 0.9, 0, 1)[..., None]
_c = np.array((0.055, 0.035, 0.022)) * (1 - _k) + np.array((0.74, 0.66, 0.50)) * _k
_c = _c + (vnoise(128, 1024, 64, 30)[..., None] - 0.5) * 0.10
M_rod = material("Sung_CanDan", rough=0.33, maps=(image("can_dan_color", _c), None, None), coat=0.2)

_n = vnoise(256, 256, 24, 24) * 0.7 + vnoise(256, 256, 90, 90) * 0.3
M_brass = material("KimLoai_Dong", metal=0.9, maps=(
    image("dong_color", np.array((0.42, 0.33, 0.19)) + (_n[..., None] - 0.5) * 0.28),
    image("dong_rough", 0.30 + 0.35 * _n, data=True), None))
M_steel = material("KimLoai_DayDan", color=(0.62, 0.62, 0.60), metal=1.0, rough=0.28)
M_hole = material("Lo_Toi", color=(0.008, 0.005, 0.003), rough=0.9)

# ---------------------------------------------------------------- tiện ích mesh
root = bpy.data.objects.new("DanBau", None)
cols = {}
for n in ("Than", "DayDan", "CanBau", "TrungBay"):
    cols[n] = bpy.data.collections.new(n); scene.collection.children.link(cols[n])
scene.collection.objects.link(root)

def finish(name, bm, col, mats, origin=None, bevel=0.0, segs=2, sharp=35, uv="box", uvscale=(1.16, 0.11)):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        edges = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(30)]
        bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=segs, profile=0.5,
                        affect="EDGES", clamp_overlap=True)
    bm.normal_update()
    if uv == "box":                # chiếu hộp, U dọc trục X để vân gỗ chạy dọc thân
        layer = bm.loops.layers.uv.verify()
        su, sv = uvscale
        for f in bm.faces:
            ax = max(range(3), key=lambda i: abs(f.normal[i]))
            for lp in f.loops:
                p = lp.vert.co
                a, b = ((p.y, p.z) if ax == 0 else (p.x, p.z) if ax == 1 else (p.x, p.y))
                lp[layer].uv = (a / su + 0.5, b / sv + (0.5 if ax == 2 else 0.0))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats:
        me.materials.append(m)
    me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(sharp))
    ob = bpy.data.objects.new(name, me); cols[col].objects.link(ob)
    o = Vector(origin) if origin else Vector((0, 0, 0))
    me.transform(Matrix.Translation(-o)); ob.location = o
    ob.parent = root
    return ob

def loft(bm, rings, mat=0, caps=True):
    """rings: list các vòng điểm cùng số đỉnh -> khối kín"""
    vs = [[bm.verts.new(p) for p in r] for r in rings]
    n = len(vs[0])
    for a, b in zip(vs, vs[1:]):
        for i in range(n):
            f = bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])); f.material_index = mat
    if caps:
        for r in (vs[0][::-1], vs[-1]):
            f = bm.faces.new(r); f.material_index = mat

def box(bm, center, size, mat=0, rot=None):
    res = bmesh.ops.create_cube(bm, size=1)
    m = Matrix.Translation(center) @ (rot or Matrix()) @ Matrix.Diagonal((*size, 1))
    bmesh.ops.transform(bm, matrix=m, verts=res["verts"])
    for f in {f for v in res["verts"] for f in v.link_faces}:
        f.material_index = mat

def cyl(bm, p0, p1, r, seg=20, mat=0, r2=None):
    p0, p1 = Vector(p0), Vector(p1); d = (p1 - p0).normalized()
    a = d.orthogonal().normalized(); b = d.cross(a)
    ring = lambda p, rr: [p + (a * math.cos(2 * math.pi * i / seg) + b * math.sin(2 * math.pi * i / seg)) * rr for i in range(seg)]
    loft(bm, [ring(p0, r), ring(p1, r if r2 is None else r2)], mat)

def tube(bm, pts, radii, seg, mat=0, uvmode=True):
    """ống theo đường gấp khúc, khung song song truyền dọc đường"""
    pts = [Vector(p) for p in pts]
    rings, n = [], None
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        n = d.orthogonal() if n is None else (n - d * n.dot(d))
        n.normalize(); b = d.cross(n)
        rings.append([p + (n * math.cos(2 * math.pi * k / seg) + b * math.sin(2 * math.pi * k / seg)) * radii[i] for k in range(seg)])
    vs = [[bm.verts.new(q) for q in r] for r in rings]
    layer = bm.loops.layers.uv.verify()
    for i, (a, b) in enumerate(zip(vs, vs[1:])):
        for k in range(seg):
            f = bm.faces.new((a[k], a[(k + 1) % seg], b[(k + 1) % seg], b[k])); f.material_index = mat
            us = (i, i, i + 1, i + 1); ws = (k, k + 1, k + 1, k)
            for lp, u, w in zip(f.loops, us, ws):
                lp[layer].uv = (u / (len(pts) - 1), w / seg)
    for r in (vs[0][::-1], vs[-1]):
        f = bm.faces.new(r); f.material_index = mat

def catmull(ctrl, n):
    p = [Vector(c) for c in ctrl]; p = [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    segs = len(p) - 3
    for s in range(n + 1):
        t = s / n * segs; i = min(int(t), segs - 1); t -= i
        a, b, c, d = p[i:i + 4]
        out.append(0.5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t ** 3))
    return out

# ---------------------------------------------------------------- THÂN ĐÀN
NX = 40
xs = [X0 + L * i / NX for i in range(NX + 1)]

# hai thành bên
for sign, name in ((-1, "Than_ThanhTruoc"), (1, "Than_ThanhSau")):
    bm = bmesh.new()
    rings = []
    for i, x in enumerate(xs):
        yo, yi = sign * half_w(x), sign * (half_w(x) - WALL)
        xb = x + (SLANT if i == NX else 0)
        rings.append([(xb, yo, 0), (xb, yi, 0), (x, yi, height(x)), (x, yo, height(x))])
    loft(bm, rings)
    finish(name, bm, "Than", [M_side], bevel=0.0018)

# hai tấm bịt đầu (đầu to vát)
bm = bmesh.new()
for xa, xb_top, xb_bot, xr in ((X0, X0 + 0.012, X0 + 0.012, X0), (X1 - 0.013, X1, X1 + SLANT, X1)):
    w = half_w(xr) - WALL + 0.0004; h = height(xr) - 0.0015
    loft(bm, [[(xa, -w, 0.0003), (xa, w, 0.0003), (xa, w, h), (xa, -w, h)],
              [(xb_bot, -w, 0.0003), (xb_bot, w, 0.0003), (xb_top, w, h), (xb_top, -w, h)]])
finish("Than_DauDan", bm, "Than", [M_side], bevel=0.0012, uvscale=(0.25, 0.11))

# mặt đàn vồng nhẹ
NY = 12
bm = bmesh.new()
rings = []
for x in [X0 + 0.0115] + xs[1:-1] + [X1 - 0.0125]:
    w = half_w(x) - WALL + 0.0005
    ys = [-w + 2 * w * j / NY for j in range(NY + 1)]
    rings.append([(x, y, top_z(x, y)) for y in ys] + [(x, y, top_z(x, y) - TOP_T) for y in reversed(ys)])
loft(bm, rings)
finish("Than_MatDan", bm, "Than", [M_top], bevel=0.0006, segs=1, uvscale=(1.16, 0.125))

# đáy phẳng: lỗ thoát âm chữ nhật, lỗ treo, khoang buộc dây ở đầu to
bm = bmesh.new()
rings = []
for i, x in enumerate(xs):
    w = half_w(x) - WALL + 0.0005
    a = X0 + 0.011 if i == 0 else X1 - 0.004 if i == NX else x
    rings.append([(a, -w, 0.0002), (a, w, 0.0002), (a, w, BOT_T), (a, -w, BOT_T)])
loft(bm, rings)
bottom = finish("Than_DayThung", bm, "Than", [M_side])
cut = bmesh.new()
box(cut, (0.0, 0, 0), (0.17, 0.045, 0.05))
box(cut, (X1 - 0.085, 0, 0), (0.09, 0.055, 0.05))
cyl(cut, (X0 + 0.17, 0, -0.03), (X0 + 0.17, 0, 0.03), 0.006, seg=20)
cutter = finish("Cutter", cut, "Than", [M_side])
mod = bottom.modifiers.new("lo", "BOOLEAN"); mod.object = cutter; mod.operation = "DIFFERENCE"; mod.solver = "EXACT"
dg = bpy.context.evaluated_depsgraph_get()
new_mesh = bpy.data.meshes.new_from_object(bottom.evaluated_get(dg))
bottom.modifiers.clear(); bottom.data = new_mesh; old = bpy.data.meshes.get("Than_DayThung"); bpy.data.meshes.remove(old); new_mesh.name = "Than_DayThung"
bpy.data.objects.remove(cutter)
new_mesh.shade_flat()                             # mặt phẳng quanh lỗ, smooth sẽ tạo vệt bóng

# chỉ viền sẫm dọc hai mép mặt đàn + thanh gỗ sáng ngang đầu to
bm = bmesh.new()
for sign in (-1, 1):
    pts = [(x, sign * (half_w(x) - 0.0042), height(x) + 0.0002) for x in [X0 + 0.004] + xs[1:-1] + [X1 - 0.011]]
    tube(bm, pts, [0.0024] * len(pts), 10)
finish("Than_VienMep", bm, "Than", [M_trim], uv=None, sharp=50)
bm = bmesh.new()
box(bm, (X1 - 0.0055, 0, height(X1) - 0.0012), (0.011, 2 * half_w(X1) - 0.0006, 0.0034))
finish("Than_NepDau", bm, "Than", [M_pale], bevel=0.0008, uvscale=(0.2, 0.125))

# đinh/vít cũ
bm = bmesh.new()
for x, y in ((X1 - 0.032, 0.022), (X0 + 0.022, -0.02)):
    cyl(bm, (x, y, top_z(x, y) - 0.001), (x, y, top_z(x, y) + 0.0009), 0.0033, seg=16)
for x, z in ((X1 - 0.02, 0.075), (X1 - 0.008, 0.014), (-0.02, 0.008), (0.18, 0.008), (X0 + 0.02, 0.07)):
    y = -half_w(x)
    cyl(bm, (x, y + 0.001, z), (x, y - 0.0006, z), 0.0022, seg=12)
finish("Than_DinhVit", bm, "Than", [M_brass], bevel=0.0004, segs=1)

# ---------------------------------------------------------------- NGỰA ĐÀN (2 nêm gỗ)
BRIDGES = ((X1 - 0.250, 0.0125), (X1 - 0.170, 0.0140))   # (x, cao)
bm = bmesh.new()
for x, h in BRIDGES:
    w = 0.040
    ring = lambda y: [(x - 0.0085, y, top_z(x, y) - 0.0004), (x + 0.0085, y, top_z(x, y) - 0.0004),
                      (x + 0.0012, y, top_z(x, 0) + h), (x - 0.0012, y, top_z(x, 0) + h)]
    loft(bm, [ring(-w + 2 * w * j / 6) for j in range(7)])
finish("NguaDan", bm, "DayDan", [M_pale], bevel=0.0006, segs=1, uvscale=(0.09, 0.03))

# ---------------------------------------------------------------- KHOÁ DÂY
AX = X1 - 0.105                                  # miếng đồng luồn dây trên mặt
AZ = top_z(AX, 0)
bm = bmesh.new()
box(bm, (AX, 0, AZ + 0.0004), (0.017, 0.015, 0.0016))
cyl(bm, (AX, 0, AZ + 0.0008), (AX, 0, AZ + 0.0019), 0.0028, seg=16, mat=1)
finish("Truc_MiengLuonDay", bm, "DayDan", [M_brass, M_hole], origin=(AX, 0, AZ), bevel=0.0003, segs=1)

PX, PZ = X1 - 0.060, 0.040                        # bộ lên dây bánh răng ở thành trước
PY = -half_w(PX)
bm = bmesh.new()
tilt = Matrix.Rotation(math.radians(20), 4, "Y")
P = lambda x, y, z: Vector((PX, PY, PZ)) + tilt @ Vector((x, y, z))
box(bm, P(0, -0.0012, 0), (0.036, 0.0032, 0.022), rot=tilt)
for x, z in ((-0.012, 0.0055), (-0.012, -0.0055), (0.012, 0.0055)):
    cyl(bm, P(x, -0.002, z), P(x, -0.0042, z), 0.0024, seg=12)
NT = 14                                           # bánh răng
for y, k in ((-0.0025, 0), (-0.0075, 1)):
    ring = [P(0.004 + math.cos(a) * r, y, -0.001 + math.sin(a) * r)
            for i in range(NT * 4) for a, r in [(2 * math.pi * i / (NT * 4), 0.0095 if i % 4 < 2 else 0.0074)]]
    if k == 0: g0 = ring
    else: loft(bm, [g0, ring])
cyl(bm, P(0.004, -0.007, -0.001), P(0.004, -0.0125, -0.001), 0.0034)             # trục quấn
cyl(bm, P(0.004, -0.0055, -0.0125), P(0.030, -0.0055, -0.0125), 0.0028)          # trục vít
for i in range(6):
    cyl(bm, P(-0.004 + i * 0.0028, -0.0055, -0.0125), P(-0.0028 + i * 0.0028, -0.0055, -0.0125), 0.0043, seg=16)
for x in (0.0165, -0.0055):
    box(bm, P(x, -0.0042, -0.0125), (0.0032, 0.0062, 0.008), rot=tilt)
cyl(bm, P(0.030, -0.0055, -0.0125), P(0.050, -0.0055, -0.0125), 0.0048, r2=0.0058)  # tay vặn
cyl(bm, P(0.050, -0.0055, -0.0125), P(0.054, -0.0055, -0.0125), 0.0058, r2=0.003)
finish("Truc_KhoaDay", bm, "DayDan", [M_brass], origin=(PX, PY, PZ), bevel=0.00035, segs=1)

# ---------------------------------------------------------------- CẦN ĐÀN + BẦU
RX = X0 + 0.048                                   # chân cần
RZ = top_z(RX, 0)
GZ = RZ + 0.053                                   # tâm bầu / điểm buộc dây

pts = catmull([(RX, 0, RZ - 0.012), (RX, 0, GZ), (RX - 0.001, 0, RZ + 0.13), (RX - 0.008, 0, RZ + 0.22),
               (RX - 0.024, 0, RZ + 0.30), (RX - 0.046, 0, RZ + 0.345)], 72)
radii = [0.0058 - 0.0030 * (i / 72) ** 0.8 for i in range(73)]
radii[-1] = 0.0016
bm = bmesh.new()
tube(bm, pts, radii, 16)
finish("Can_Dan", bm, "CanBau", [M_rod], origin=(RX, 0, RZ), uv=None, sharp=60)

def lathe(bm, profile, origin, axis_to_x, seg=64):
    """profile [(a, r)] bắt đầu và kết thúc trên trục (r = 0)."""
    layer = bm.loops.layers.uv.verify()
    o = Vector(origin)
    length = [0.0]
    for p, q in zip(profile, profile[1:]):
        length.append(length[-1] + math.dist(p, q))
    def pt(a, r, k):
        th = 2 * math.pi * k / seg
        c, s = math.cos(th) * r, math.sin(th) * r
        return o + (Vector((a, c, s)) if axis_to_x else Vector((c, s, a)))
    rows = []
    for a, r in profile:
        rows.append([bm.verts.new(pt(a, r, 0))] * seg if r == 0 else [bm.verts.new(pt(a, r, k)) for k in range(seg)])
    for i, (A, B) in enumerate(zip(rows, rows[1:])):
        for k in range(seg):
            quad = [(A[k], i, k), (A[(k + 1) % seg], i, k + 1), (B[(k + 1) % seg], i + 1, k + 1), (B[k], i + 1, k)]
            uniq = []
            for q in quad:
                if not any(q[0] is u[0] for u in uniq): uniq.append(q)
            f = bm.faces.new([u[0] for u in uniq])
            for lp, (_, ii, kk) in zip(f.loops, uniq):
                lp[layer].uv = (kk / seg * 2, length[ii] / length[-1])   # vòng tiện = vân

# bầu gỗ tiện: a = 0 là đuôi (-X), miệng loe quay về phía dây (+X)
GOURD = [(0.000, 0), (0.001, .0065), (.004, .0095), (.008, .0095), (.010, .0070), (.012, .0075),
         (.014, .019), (.018, .0265), (.025, .0300), (.040, .0315), (.056, .0300), (.064, .0270),
         (.070, .0262), (.074, .0290), (.079, .0355), (.083, .0390), (.087, .0400), (.0895, .0392),
         (.090, .0372), (.0878, .0355), (.0860, .0330), (.0868, .0300), (.0862, .0250),
         (.0846, .0225), (.0860, .0180), (.0858, .0140), (.0830, .0128), (.078, .0135),
         (.070, .0220), (.040, .0265), (.022, .0230), (.017, .0140), (.016, 0)]
G0 = RX - 0.045
bm = bmesh.new()
lathe(bm, GOURD, (G0, 0, GZ), axis_to_x=True)
finish("Bau_Dan", bm, "CanBau", [M_gourd], origin=(RX, 0, GZ), uv=None, sharp=40)

# đế tiện ở chân cần và đai nơi cần chui qua bầu
bm = bmesh.new()
lathe(bm, [(-0.002, 0), (-0.002, .0130), (.002, .0132), (.004, .0105), (.007, .0085), (.010, .0092),
           (.013, .0068), (.0135, 0)], (RX, 0, RZ), axis_to_x=False, seg=40)
lathe(bm, [(-0.004, 0), (-0.004, .0090), (.000, .0092), (.0035, .0068), (.004, 0)],
      (RX, 0, GZ + 0.0318), axis_to_x=False, seg=32)
finish("Can_DeCan", bm, "CanBau", [M_gourd], origin=(RX, 0, RZ), uv=None, sharp=40)

# ---------------------------------------------------------------- DÂY ĐÀN (đúng 1 dây)
R_S = 0.0006                                      # dày hơn thật để còn nhìn thấy
b1, b2 = BRIDGES
corners = [Vector((PX + 0.004, -half_w(PX) + 0.012, PZ)),           # trong thùng, ngay sau khoá
           Vector((AX, 0, AZ - 0.006)),
           Vector((AX, 0, AZ + 0.0024)),
           Vector((b2[0], 0, top_z(b2[0], 0) + b2[1] + R_S)),
           Vector((b1[0], 0, top_z(b1[0], 0) + b1[1] + R_S)),
           Vector((RX + 0.006, 0, GZ))]
path = []
for a, b in zip(corners, corners[1:]):
    d = (b - a); k = min(0.0015, d.length / 3)
    path += [a, a + d.normalized() * k, b - d.normalized() * k]
path.append(corners[-1])
for i in range(1, 17):                            # vòng buộc quanh cần
    th = math.pi * 4 * i / 16
    path.append(Vector((RX + 0.0062 * math.cos(th), 0.0062 * math.sin(th), GZ - 0.0016 * i / 16)))
bm = bmesh.new()
tube(bm, path, [R_S] * len(path), 8)
finish("Day_Dan", bm, "DayDan", [M_steel], uv=None, sharp=60)

# ---------------------------------------------------------------- TRƯNG BÀY (không xuất GLB)
def scene_obj(name, data):
    ob = bpy.data.objects.new(name, data); cols["TrungBay"].objects.link(ob); return ob

def aim(ob, at):
    ob.rotation_euler = (Vector(at) - ob.location).to_track_quat("-Z", "Y").to_euler()

prof = [(-3.0, 0.0)] + [(0.7 + 0.8 * math.sin(a), 0.8 - 0.8 * math.cos(a)) for a in (i * math.pi / 40 for i in range(21))] + [(1.5, 3.0)]
me = bpy.data.meshes.new("Nen")
verts = [(x, y, z - 0.0005) for y, z in prof for x in (-4, 4)]
me.from_pydata(verts, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)])
me.shade_smooth()
me.materials.append(material("Nen_TrungTinh", color=(0.32, 0.30, 0.275), rough=0.9))
scene_obj("Nen", me)

world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (0.75, 0.76, 0.80, 1); bg.inputs["Strength"].default_value = 0.35

for name, loc, power, size, color in (
        ("Den_Chinh", (-0.6, -1.1, 1.3), 22, 0.7, (1.0, 0.95, 0.87)),
        ("Den_Phu", (1.4, -0.7, 0.6), 7, 1.2, (0.86, 0.91, 1.0)),
        ("Den_Vien", (0.5, 0.75, 0.85), 16, 0.4, (1.0, 0.88, 0.70))):
    li = bpy.data.lights.new(name, "AREA"); li.energy = power; li.size = size; li.color = color
    ob = scene_obj(name, li); ob.location = loc; aim(ob, (0, 0, 0.1))

cams = {}
def camera(name, loc, at, lens=70, ortho=None):
    c = bpy.data.cameras.new(name); c.lens = lens
    if ortho:
        c.type = "ORTHO"; c.ortho_scale = ortho
    ob = scene_obj(name, c); ob.location = loc; aim(ob, at); cams[name] = ob

camera("Cam_34", (1.30, -1.70, 1.05), (-0.01, 0, 0.13))
camera("Cam_Ngang", (0, -3.0, 0.60), (0, 0, 0.19), ortho=1.34)
camera("Cam_Tren", (0, 0, 3.0), (0, 0, 0), ortho=1.34)
camera("Cam_ChinhDien", (3.0, 0, 0.75), (0, 0, 0.20), ortho=0.56)
scene.camera = cams["Cam_34"]

scene.render.engine = "CYCLES"
scene.cycles.samples = 96
scene.cycles.use_denoising = True
try:
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"; prefs.get_devices()
    for d in prefs.devices: d.use = True
    scene.cycles.device = "GPU"
except Exception as e:
    print("GPU không dùng được, render CPU:", e)

# ---------------------------------------------------------------- KIỂM TRA + XUẤT
def check_meshes(objs):
    tris = 0
    for ob in objs:
        bm = bmesh.new(); bm.from_mesh(ob.data)
        bad = sum(1 for e in bm.edges if not e.is_manifold)
        assert bad == 0, f"{ob.name}: {bad} cạnh non-manifold"
        assert bm.calc_volume(signed=True) > 0, f"{ob.name}: normals quay vào trong"
        tris += len(bm.calc_loop_triangles()); bm.free()
        assert all(abs(s - 1) < 1e-6 for s in ob.scale) and ob.rotation_euler.to_quaternion().angle < 1e-6, ob.name
    return tris

model = [o for o in scene.objects if o.type == "MESH" and o.parent == root]
tris = check_meshes(model)
assert tris < 60000, tris
assert sum(o.name.startswith("Day_Dan") for o in model) == 1

blend = os.path.join(ROOT_DIR, "blender", "ART-04_Dan_Bau.blend")
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=blend)

bpy.ops.object.select_all(action="DESELECT")
for o in model + [root]:
    o.select_set(True)
glb = os.path.join(EXP, "dan-bau-vietnam.glb")
bpy.ops.export_scene.gltf(filepath=glb, export_format="GLB", use_selection=True, export_apply=True,
                          export_image_format="AUTO")

if "--no-render" not in sys.argv:
    for cam, fname, res in (("Cam_34", "dan-bau-preview.png", (1920, 1280)),
                            ("Cam_Ngang", "dan-bau-view-ngang.png", (1800, 750)),
                            ("Cam_Tren", "dan-bau-view-tren.png", (1800, 500)),
                            ("Cam_ChinhDien", "dan-bau-view-chinhdien.png", (900, 1000))):
        scene.camera = cams[cam]
        scene.render.resolution_x, scene.render.resolution_y = res
        scene.render.filepath = os.path.join(EXP, fname)
        bpy.ops.render.render(write_still=True)

# nhập lại GLB để chắc chắn đủ mesh / vật liệu / texture
names = sorted(o.name for o in model)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
got = [o for o in bpy.context.scene.objects if o.type == "MESH"]
assert sorted(o.name for o in got) == names, [o.name for o in got]
assert all(o.data.materials and all(o.data.materials) for o in got)
for o in got:
    for m in o.data.materials:
        for n in m.node_tree.nodes:
            if n.type == "TEX_IMAGE":
                assert n.image and n.image.size[0] > 0, m.name
                assert o.data.uv_layers, o.name
size = os.path.getsize(glb) / 1e6
assert size < 8, size
print(f"OK: {len(got)} mesh, {tris} tris, {len(bpy.data.materials)} vật liệu, {len(bpy.data.images)} texture, GLB {size:.2f} MB")
