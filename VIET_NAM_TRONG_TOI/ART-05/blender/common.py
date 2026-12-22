"""ART-05 phần dùng chung: texture, mesh xoay theo biên dạng nón, scene bảo tàng, xuất GLB.
Dựng cả hai mẫu + .blend + preview:
    blender -b --factory-startup --python blender/common.py [-- --no-render]
Đơn vị mét, Z lên, vành nón ở z = 0.
"""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TEX = os.path.join(ROOT, "textures")
EXP = os.path.join(ROOT, "exports")
os.makedirs(TEX, exist_ok=True)
os.makedirs(EXP, exist_ok=True)
TAU = math.tau
RNG = np.random.default_rng(5)


# ---------------------------------------------------------------- texture
def vnoise(h, w, cy, cx):
    """value noise cy x cx ô, tuần hoàn theo chiều ngang (U quanh nón)"""
    g = RNG.random((cy + 2, cx))
    y = np.linspace(0, cy, h, endpoint=False); x = np.linspace(0, cx, w, endpoint=False)
    iy, ix = y.astype(int), x.astype(int)
    fy, fx = y - iy, x - ix
    fy = (fy * fy * (3 - 2 * fy))[:, None]; fx = fx * fx * (3 - 2 * fx)
    j = (ix + 1) % cx
    a = g[iy][:, ix]; b = g[iy][:, j]; c = g[iy + 1][:, ix]; d = g[iy + 1][:, j]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def image(name, arr, data=False, fmt="JPEG"):
    """arr: hàng 0 = v 0. 2D, RGB hoặc RGBA trong [0,1]."""
    if arr.ndim == 2:
        arr = np.dstack([arr] * 3)
    h, w, c = arr.shape
    rgba = np.ones((h, w, 4), np.float32); rgba[..., :c] = np.clip(arr, 0, 1)
    img = bpy.data.images.new(name, w, h, alpha=c == 4)
    if data:
        img.colorspace_settings.name = "Non-Color"
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = os.path.join(TEX, name + (".jpg" if fmt == "JPEG" else ".png"))
    img.file_format = fmt
    img.save()
    img.source = "FILE"; img.reload(); img.pack()
    return img


def normal_from_height(name, h, strength):
    if h.shape[1] > 512:                                   # nửa độ phân giải cho nhẹ web
        h = (h[::2, ::2] + h[1::2, ::2] + h[::2, 1::2] + h[1::2, 1::2]) / 4
    gy, gx = np.gradient(h)
    n = np.dstack([-gx * strength, -gy * strength, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return image(name, n * 0.5 + 0.5, data=True, fmt="PNG")


def material(name, color=(0.8, 0.8, 0.8), rough=0.6, metal=0.0, tex=None, normal=None,
             alpha=False, emit=None, nstrength=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["IOR"].default_value = 1.45

    def node(img):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
        return t
    if tex:
        t = node(tex)
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        if alpha:  # Round -> glTF alphaMode MASK
            r = nt.nodes.new("ShaderNodeMath"); r.operation = "ROUND"
            nt.links.new(t.outputs["Alpha"], r.inputs[0])
            nt.links.new(r.outputs[0], b.inputs["Alpha"])
    if normal:
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = nstrength
        nt.links.new(node(normal).outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    if emit:
        nt.links.new(node(emit).outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 1.0
        b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    return m


class Canvas:
    """vẽ vector đơn giản lên mảng RGBA, toạ độ x,y trong [-1,1], y hướng lên"""
    def __init__(self, w=512, h=512):
        self.a = np.zeros((h, w, 4), np.float32)
        self.x, self.y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h))

    def _put(self, mask, col):
        self.a[mask] = (*col, 1)

    def line(self, pts, width, col, taper=1.0):
        h, w = self.x.shape
        for i in range(len(pts) - 1):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]
            r = width / 2 * (1 + (taper - 1) * i / max(len(pts) - 2, 1))
            c0 = max(int((min(x0, x1) - r + 1) / 2 * w), 0); c1 = int((max(x0, x1) + r + 1) / 2 * w) + 2
            r0 = max(int((min(y0, y1) - r + 1) / 2 * h), 0); r1 = int((max(y0, y1) + r + 1) / 2 * h) + 2
            X, Y = self.x[r0:r1, c0:c1], self.y[r0:r1, c0:c1]
            dx, dy = x1 - x0, y1 - y0
            t = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1)
            self.a[r0:r1, c0:c1][np.hypot(X - x0 - t * dx, Y - y0 - t * dy) <= r] = (*col, 1)

    def ellipse(self, cx, cy, rx, ry, col, ang=0.0):
        c, s = math.cos(ang), math.sin(ang)
        dx, dy = self.x - cx, self.y - cy
        u, v = dx * c + dy * s, -dx * s + dy * c
        self._put((u / rx) ** 2 + (v / ry) ** 2 <= 1, col)

    def poly(self, pts, col):
        inside = np.zeros(self.x.shape, bool)
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if y0 == y1:
                continue
            cross = (self.y > min(y0, y1)) & (self.y <= max(y0, y1))
            inside ^= cross & (self.x < x0 + (self.y - y0) * (x1 - x0) / (y1 - y0))
        self._put(inside, col)


def catmull(ctrl, n):
    P = [Vector(p) for p in ctrl]
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    out = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(P[-2])
    return out


# ---------------------------------------------------------------- mesh
class Hat:
    """biên dạng nón: s = 0 ở đỉnh, 1 ở vành; off > 0 là ra phía ngoài"""
    def __init__(self, R, H, bulge):
        self.R, self.H, self.bulge = R, H, bulge
        self.slant = math.hypot(R, H)

    def rz(self, s, off=0.0):
        r = self.R * s
        z = self.H * (1 - s) + self.bulge * math.sin(math.pi * s)
        dr, dz = self.R, -self.H + self.bulge * math.pi * math.cos(math.pi * s)
        L = math.hypot(dr, dz)
        return r - dz / L * off, z + dr / L * off

    def pt(self, s, th, off=0.0):
        r, z = self.rz(s, off)
        return Vector((r * math.cos(th), r * math.sin(th), z))


def obj(name, verts, faces, mat, col, uvs=None, smooth=True):
    """uvs: danh sách uv theo từng loop của faces"""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if uvs:
        lay = me.uv_layers.new(name="UVMap")
        lay.data.foreach_set("uv", np.array(uvs, np.float32).ravel())
    if smooth:
        me.shade_smooth()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def grid(name, P, uv, mat, col, flip=False):
    """P[i][j] lưới điểm, uv(i, j) -> (u, v). Pháp tuyến mặc định = dP/di x dP/dj."""
    n, m = len(P), len(P[0])
    verts = [p for row in P for p in row]
    faces, uvs = [], []
    for i in range(n - 1):
        for j in range(m - 1):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if flip:
                q.reverse()
            faces.append([a * m + b for a, b in q])
            uvs += [uv(a, b) for a, b in q]
    return obj(name, verts, faces, mat, col, uvs)


def shell(name, hat, off, mat, col, inward=False, s0=0.012, s1=1.0, ns=48, nt=240, strips=0, step=0.0):
    """mặt tròn xoay. strips > 0: từng mảng lá chồng mép (bậc cao `step`)."""
    ss = np.linspace(s0, s1, ns)

    def rows(t0, t1, k, o0, o1):
        return [[hat.pt(s, t0 + (t1 - t0) * j / k, off + o0 + (o1 - o0) * j / k) for j in range(k + 1)] for s in ss]
    if not strips:
        return grid(name, rows(0, TAU, nt, 0, 0), lambda i, j: (j / nt, ss[i]), mat, col, inward)
    k = max(nt // strips, 2)
    parts = [grid(f"{name}_{n:02d}", rows(TAU * n / strips, TAU * (n + 1) / strips, k, 0, step),
                  lambda i, j, n=n: ((n + j / k) / strips, ss[i]), mat, col, inward) for n in range(strips)]
    return join(parts, name)


def join(objs, name):
    with bpy.context.temp_override(active_object=objs[0], selected_editable_objects=objs):
        bpy.ops.object.join()
    objs[0].name = objs[0].data.name = name
    return objs[0]


def tube(name, pts, radius, mat, col, seg=6, closed=False, urep=1.0):
    """ống quấn theo đường gấp khúc; pháp tuyến hướng ra"""
    n = len(pts)
    rings, prev = [], None
    for i, p in enumerate(pts):
        a = pts[(i - 1) % n] if closed or i > 0 else p
        b = pts[(i + 1) % n] if closed or i < n - 1 else p
        t = (b - a).normalized()
        if prev is None:
            u = t.orthogonal().normalized()
        else:
            u = (prev - t * prev.dot(t)).normalized()
        prev = u
        v = t.cross(u)
        rr = radius(i / (n - 1)) if callable(radius) else radius
        rings.append([p + (u * math.cos(TAU * k / seg) + v * math.sin(TAU * k / seg)) * rr for k in range(seg + 1)])
    if closed:
        rings.append(rings[0])
    m = len(rings) - 1
    return grid(name, rings, lambda i, j: (i / m * urep, j / seg), mat, col, flip=True)


def ring_pts(hat, s, off, n=192):
    return [hat.pt(s, TAU * k / n, off) for k in range(n)]


def helix(hat, s, off, rad, turns, per=8):
    """sợi chỉ quấn quanh vành"""
    out = []
    for k in range(turns * per):
        th = TAU * k / (turns * per)
        a = TAU * k / per
        c = hat.pt(s, th, off)
        radial = Vector((math.cos(th), math.sin(th), 0))
        out.append(c + radial * math.cos(a) * rad + Vector((0, 0, math.sin(a) * rad)))
    return out


def stitches(name, hat, items, mat, col, length=0.0035, width=0.0006):
    """items: (s, th, off, hướng) hướng = 0 dọc biên dạng. Mỗi mũi 1 hạt 8 mặt."""
    verts, faces = [], []
    for s, th, off, ang in items:
        p = hat.pt(s, th, off)
        a, b = hat.pt(min(s + 0.004, 1.0), th, off), hat.pt(max(s - 0.004, 0.0), th, off)
        ds = (a - b).normalized()
        dt = Vector((-math.sin(th), math.cos(th), 0))
        nrm = ds.cross(dt).normalized()
        d = ds * math.cos(ang) + dt * math.sin(ang)
        e = nrm.cross(d).normalized()
        k = len(verts)
        verts += [p + d * length / 2, p - d * length / 2, p + e * width, p - e * width,
                  p + nrm * width, p - nrm * width]
        for x, y in ((0, 2), (2, 1), (1, 3), (3, 0)):
            faces += [[k + x, k + y, k + 4], [k + y, k + x, k + 5]]
    ob = obj(name, verts, faces, mat, col, smooth=False)
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free()
    return ob


def ribbon(name, path, width_dir, width, thick, mat, col):
    """dải vải dẹt có độ dày, mặt cắt chữ nhật bo nhẹ"""
    n = len(path)
    rings = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        w = width_dir(i / (n - 1))
        w = (w - t * w.dot(t)).normalized()
        h = t.cross(w)
        W = width(i / (n - 1)) / 2 if callable(width) else width / 2
        sec = [(-W, 0), (-W * .9, thick / 2), (0, thick * .7), (W * .9, thick / 2), (W, 0),
               (W * .9, -thick / 2), (0, -thick * .3), (-W * .9, -thick / 2), (-W, 0)]
        rings.append([p + w * x + h * y for x, y in sec])
    return grid(name, rings, lambda i, j: (i / (n - 1) * 12, j / 8), mat, col)


def lathe(name, profile, mat, col, seg=32):
    """profile [(r, z)] từ trên xuống"""
    P = [[Vector((r * math.cos(TAU * j / seg), r * math.sin(TAU * j / seg), z)) for j in range(seg + 1)]
         for r, z in profile]
    return grid(name, P, lambda i, j: (j / seg, i / (len(profile) - 1)), mat, col)


def fabric_maps(name, base):
    y, x = np.mgrid[0:256, 0:256]
    weave = 0.5 + 0.25 * np.sin(x * TAU / 8) * np.sign(np.sin(y * TAU / 16)) + 0.25 * np.sin(y * TAU / 8)
    k = 0.88 + 0.24 * (weave - 0.5) + 0.1 * (vnoise(256, 256, 64, 64) - 0.5)
    return image(name + "_color", np.array(base) * k[..., None]), normal_from_height(name + "_normal", weave, 1.2)


# ---------------------------------------------------------------- kiểm tra
def check(objs, hat, quai_names):
    """mesh sạch + quai không xuyên thân nón"""
    tris = 0
    for o in objs:
        me = o.data
        me.calc_loop_triangles()
        tris += len(me.loop_triangles)
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co)
        assert np.isfinite(co).all(), o.name + ": toạ độ NaN"
        assert len(me.polygons), o.name + ": rỗng"
        bm = bmesh.new(); bm.from_mesh(me)
        loose = sum(1 for v in bm.verts if not v.link_faces)
        flat = sum(1 for f in bm.faces if f.calc_area() < 1e-11)
        bm.free()
        assert loose == 0, f"{o.name}: {loose} đỉnh rời"
        assert flat == 0, f"{o.name}: {flat} mặt suy biến"
        if o.name in quai_names:
            for v in me.vertices:
                r, z = math.hypot(v.co.x, v.co.y), v.co.z
                if z > 0.004:
                    pr = [hat.rz(k / 200) for k in range(201)][::-1]      # z tăng dần
                    assert r < np.interp(z, [p[1] for p in pr], [p[0] for p in pr]), f"{o.name} xuyên nón tại r={r:.3f} z={z:.3f}"
    print(f"CHECK OK: {len(objs)} object, {tris} tam giác")
    return tris


def export_glb(col, path):
    bpy.ops.object.select_all(action="DESELECT")
    for o in col.objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", use_selection=True, export_apply=True,
                              export_yup=True, export_image_format="AUTO", export_draco_mesh_compression_enable=False)
    print("GLB", path, f"{os.path.getsize(path) / 1e6:.2f} MB")


# ---------------------------------------------------------------- scene bảo tàng
def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    try:
        p = bpy.context.preferences.addons["cycles"].preferences
        p.compute_device_type = "METAL"; p.get_devices()
        for d in p.devices:
            d.use = True
        sc.cycles.device = "GPU"
    except Exception as e:
        print("CPU render:", e)
    sc.cycles.samples = 64
    sc.cycles.use_denoising = True
    sc.render.resolution_x, sc.render.resolution_y = 1400, 1050
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = 0.3
    w = bpy.data.worlds.new("Kem"); w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.82, 0.76, 0.65, 1)
    bg.inputs["Strength"].default_value = 0.42
    sc.world = w
    return sc


def collection(name):
    c = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(c)
    return c


def look(ob, at):
    ob.rotation_euler = (Vector(at) - ob.location).to_track_quat("-Z", "Y").to_euler()


def light(col, name, loc, at, energy, size, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, "AREA"); l.energy = energy; l.size = size; l.color = color
    o = bpy.data.objects.new(name, l); o.location = loc; look(o, at); col.objects.link(o)
    return o


def museum(col, xs=(0.0,), lift=0.20):
    """sàn, bệ và cọc đỡ (không xuất GLB), đèn mềm"""
    stone = material("Be_" + col.name, (0.62, 0.55, 0.45), 0.8)
    floor = material("San_" + col.name, (0.74, 0.68, 0.57), 0.9)
    wood = material("Coc_" + col.name, (0.09, 0.045, 0.02), 0.45)
    obj("San", [(-4, -4, 0), (4, -4, 0), (4, 4, 0), (-4, 4, 0)], [[0, 1, 2, 3]], floor, col, smooth=False)
    for x in xs:
        o = lathe("Be", [(0, 0.035), (0.135, 0.035), (0.14, 0.03), (0.14, 0.0005)], stone, col, 96)
        o.location.x = x; o.data.set_sharp_from_angle(angle=0.6)
        c = lathe("Coc", [(0, 1), (0.006, 1), (0.006, 0)], wood, col, 20)
        c.location = (x, 0, 0.035); c.scale.z = lift + 0.115          # đỉnh cọc nằm trong lòng nón, dưới chóp; c.data.set_sharp_from_angle(angle=0.6)
    w = max(abs(x) for x in xs) + 0.6
    light(col, "Key", (-w, -0.9, 1.3), (0, 0, lift), 14 * w, 0.9, (1, 0.95, 0.86))
    light(col, "Fill", (w + 0.3, -0.5, 0.6), (0, 0, lift), 4 * w, 1.2, (0.9, 0.93, 1))
    light(col, "Rim", (0.4, 1.1, 1.0), (0, 0, lift), 9 * w, 0.5)


def shot(path, loc, at, lens=85, ortho=None, res=(1400, 1050)):
    sc = bpy.context.scene
    cam = bpy.data.cameras.new(os.path.basename(path)[:-4])
    cam.lens = lens
    if ortho:
        cam.type = "ORTHO"; cam.ortho_scale = ortho
    o = bpy.data.objects.new("CAM_" + cam.name, cam)
    o.location = loc; look(o, at); sc.collection.objects.link(o)
    sc.camera = o
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


def view_set(prefix, col_model, stage, hat, lift, closeup):
    """5 góc bắt buộc. Mô hình đã được nâng lên `lift`."""
    mid = (0, 0, lift + hat.H * 0.35)
    shot(f"{EXP}/{prefix}-1-chinhdien.png", (0, -1.75, lift + hat.H * 0.45), (0, 0, lift + 0.02), 100)
    d = 1.35
    shot(f"{EXP}/{prefix}-2-nghieng45.png", (-d * .5, -d * .5, lift + d * .707), (0, 0, lift + 0.02), 75)
    shot(f"{EXP}/{prefix}-3-tren.png", (0, -0.001, lift + 2.0), (0, 0, lift), ortho=hat.R * 2.5, res=(1200, 1200))
    hidden = [o for o in stage.objects if o.type == "MESH"]
    for o in hidden:
        o.hide_render = True
    extra = light(stage, "Duoi", (-0.5, -0.6, lift - 0.7), (0, 0, lift), 7, 0.8)
    shot(f"{EXP}/{prefix}-4-mattrong.png", (0.12, -0.55, lift - 0.95), (0, 0, lift + 0.03), 80, res=(1200, 1200))
    bpy.data.objects.remove(extra)
    for o in hidden:
        o.hide_render = False
    shot(f"{EXP}/{prefix}-5-canchat.png", closeup[0], closeup[1], 100)


if __name__ == "__main__":
    sys.path.insert(0, HERE)
    import common, build_non_la_hue as hue, build_non_ngua_phu_gia as ngua
    render = "--no-render" not in sys.argv
    common.new_scene()
    scenes = []
    for mod, title, x in ((hue, "Non_La_Hue", -0.29), (ngua, "Non_Ngua_Phu_Gia", 0.29)):
        sc = bpy.context.scene if not scenes else bpy.data.scenes.new(title)
        if scenes:
            for a in ("world",):
                setattr(sc, a, scenes[0].world)
        sc.name = title
        bpy.context.window.scene = sc
        if scenes:
            sc.render.engine = "CYCLES"; sc.cycles.device = scenes[0].cycles.device
            sc.cycles.samples = 64; sc.cycles.use_denoising = True
            sc.view_settings.view_transform = "Standard"; sc.view_settings.exposure = 0.3
        mc = common.collection(title)
        mod.build(mc)
        stage = common.collection("Trung_Bay_" + title)
        common.museum(stage, lift=mod.LIFT)
        for o in mc.objects:
            o.location.z += mod.LIFT
        cam = bpy.data.cameras.new("CAM34_" + title); cam.lens = 80
        co = bpy.data.objects.new(cam.name, cam); co.location = (-0.68, -0.68, mod.LIFT + 0.95)
        common.look(co, (0, 0, mod.LIFT + 0.05)); sc.collection.objects.link(co); sc.camera = co
        scenes.append(sc)

    # scene so sánh: hai bệ, dùng lại mesh
    cmp_ = bpy.data.scenes.new("So_Sanh")
    bpy.context.window.scene = cmp_
    cmp_.world = scenes[0].world
    cmp_.render.engine = "CYCLES"; cmp_.cycles.device = scenes[0].cycles.device
    cmp_.cycles.samples = 96; cmp_.cycles.use_denoising = True
    cmp_.view_settings.view_transform = "Standard"; cmp_.view_settings.exposure = 0.3
    for sc, x in zip(scenes, (-0.27, 0.27)):
        inst = bpy.data.objects.new("Ban_sao_" + sc.name, None)
        inst.instance_type = "COLLECTION"; inst.instance_collection = sc.collection.children[0]
        inst.location.x = x
        cmp_.collection.objects.link(inst)
    stage = common.collection("Trung_Bay_So_Sanh")
    common.museum(stage, xs=(-0.27, 0.27), lift=hue.LIFT)
    if render:
        common.shot(f"{EXP}/ART-05-preview.png", (0, -1.75, 1.15), (0, 0, 0.21), 70, res=(1920, 1080))
    else:
        cam = bpy.data.cameras.new("CAM_SoSanh"); cam.lens = 70
        co = bpy.data.objects.new(cam.name, cam); co.location = (0, -1.75, 1.15)
        common.look(co, (0, 0, 0.21)); cmp_.collection.objects.link(co); cmp_.camera = co
    bpy.context.window.scene = scenes[0]
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, "ART-05_Non_La_Vietnam.blend"), compress=True)
    print("DONE")
