"""Dựng các mô hình DIỄN HỌA đơn giản (trống đồng, nón lá) và xuất GLB.
Không phải bản quét hay bản sao chính xác của hiện vật nào; hoa văn chỉ mang tính gợi hình.
Dùng: blender -b -P scripts/models/build_models.py -- public/assets/models/artifacts
"""
import math, sys
import bpy, bmesh

OUT = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "."


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def revolve(name, profile, segs=64):
    """Quay đường viền (r, z) quanh trục Z thành lưới kín theo chiều quay."""
    bm = bmesh.new()
    rings = []
    for r, z in profile:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)])
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((a[i], a[j], b[j], b[i]))
    for ring in (rings[0], rings[-1]):  # bịt hai đầu nếu r > 0
        if ring[0].co.xy.length > 1e-6:
            bm.faces.new(ring)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = True
    return ob


def mat(name, color, metallic, rough):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Metallic"].default_value = metallic
    b.inputs["Roughness"].default_value = rough
    return m


def export(objs, fname):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{fname}", export_format="GLB", use_selection=True, export_yup=True)


def trong_dong():
    reset()
    bronze = mat("dong", (0.55, 0.36, 0.16, 1), 0.45, 0.45)
    # (bán kính, độ cao) mét; mặt trống loe ra, tang phình, thân thắt, chân loe
    prof = [(0.0, 0.50), (0.30, 0.50), (0.31, 0.49), (0.31, 0.47), (0.27, 0.43), (0.24, 0.36), (0.22, 0.25), (0.20, 0.15),
            (0.21, 0.08), (0.25, 0.0), (0.25, -0.02), (0.22, -0.02), (0.19, 0.06), (0.17, 0.15), (0.18, 0.30), (0.20, 0.42), (0.0, 0.42)]
    body = revolve("TrongDong_than", prof)
    body.data.materials.append(bronze)
    parts = [body]
    # đường gờ đồng tâm trên mặt trống
    for r in (0.10, 0.17, 0.23, 0.28):
        parts.append(revolve(f"gờ_{r}", [(r - 0.004, 0.498), (r - 0.004, 0.506), (r + 0.004, 0.506), (r + 0.004, 0.498)], 64))
    # ngôi sao nhiều cánh ở tâm (diễn họa)
    n = 14
    bm = bmesh.new()
    pts = [(0.095 if i % 2 == 0 else 0.04) for i in range(2 * n)]
    top = [bm.verts.new((pts[i] * math.cos(math.pi * i / n), pts[i] * math.sin(math.pi * i / n), 0.512)) for i in range(2 * n)]
    bot = [bm.verts.new((v.co.x, v.co.y, 0.498)) for v in top]
    bm.faces.new(top)
    for i in range(2 * n):
        j = (i + 1) % (2 * n)
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("sao")
    bm.to_mesh(me)
    bm.free()
    star = bpy.data.objects.new("sao", me)
    bpy.context.collection.objects.link(star)
    parts.append(star)
    # bốn quai ở phần tang
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 4
        bpy.ops.mesh.primitive_torus_add(major_radius=0.05, minor_radius=0.011, major_segments=24, minor_segments=8,
                                         location=(0.235 * math.cos(a), 0.235 * math.sin(a), 0.36), rotation=(math.pi / 2, 0, a + math.pi / 2))
        parts.append(bpy.context.object)
    for p in parts[1:]:
        p.data.materials.append(bronze)
    export(parts, "trong-dong.glb")


def non_la():
    reset()
    straw = mat("la", (0.86, 0.74, 0.46, 1), 0.0, 0.85)
    cord = mat("day", (0.72, 0.1, 0.12, 1), 0.0, 0.6)
    # hình nón thấp, mặt ngoài có các gờ vòng (khung vành)
    R, H = 0.25, 0.20
    prof = [(0.0, H)]
    n = 12
    for i in range(1, n + 1):
        t = i / n
        r, z = R * t, H * (1 - t)
        prof.append((r, z))
        if i < n:
            prof.append((r + 0.0025, z - 0.002))
    prof += [(R - 0.01, -0.004), (0.0, -0.004)]  # mặt trong
    hat = revolve("NonLa", prof, 72)
    hat.data.materials.append(straw)
    parts = [hat]
    # quai: hai dây buộc ở mép trong, thả xuống
    for s in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.09, minor_radius=0.004, major_segments=32, minor_segments=6,
                                         location=(s * 0.17, 0, -0.07), rotation=(0, math.pi / 2, 0))
        c = bpy.context.object
        c.data.materials.append(cord)
        parts.append(c)
    export(parts, "non-la.glb")


def prim(ob, material, parts):
    ob = bpy.context.object
    ob.data.materials.append(material)
    parts.append(ob)
    return ob


def ao_dai():
    reset()
    silk = mat("lua", (0.72, 0.12, 0.14, 1), 0.0, 0.55)
    pants = mat("quan", (0.95, 0.92, 0.82, 1), 0.0, 0.7)
    # thân áo: cổ đứng, vai, ngực, eo thon, hông (mặt cắt bầu dục)
    prof = [(0.07, 1.50), (0.075, 1.44), (0.19, 1.38), (0.21, 1.26), (0.17, 1.08), (0.20, 0.92), (0.20, 0.90), (0.0, 0.90)]
    torso = revolve("AoDai_than", prof, 48)
    torso.scale = (1.0, 0.62, 1.0)
    torso.data.materials.append(silk)
    parts = [torso]
    # tà trước và tà sau dài, xẻ hai bên
    for y in (-1, 1):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y * 0.115, 0.62), scale=(0.40, 0.012, 0.56))
        prim(None, silk, parts)
    # tay áo
    for x in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=0.62, location=(x * 0.30, 0, 1.12), rotation=(0, -x * math.radians(28), 0))
        prim(None, silk, parts)
    # quần
    for x in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.10, depth=0.88, location=(x * 0.11, 0, 0.46))
        prim(None, pants, parts)
    export(parts, "ao-dai.glb")


def dan_bau():
    reset()
    wood = mat("go", (0.36, 0.2, 0.1, 1), 0.0, 0.55)
    metal = mat("day", (0.8, 0.8, 0.75, 1), 0.8, 0.3)
    gourd = mat("bau", (0.75, 0.55, 0.25, 1), 0.0, 0.6)
    parts = []
    # thân đàn: hộp thon dần về một đầu
    bm = bmesh.new()
    L, w0, w1, h = 1.1, 0.16, 0.10, 0.08
    v = [bm.verts.new(c) for c in [(-L / 2, -w0 / 2, 0), (-L / 2, w0 / 2, 0), (L / 2, w1 / 2, 0), (L / 2, -w1 / 2, 0),
                                   (-L / 2, -w0 / 2, h), (-L / 2, w0 / 2, h), (L / 2, w1 / 2, h * 0.8), (L / 2, -w1 / 2, h * 0.8)]]
    for f in ((0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([v[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("than_dan")
    bm.to_mesh(me)
    bm.free()
    body = bpy.data.objects.new("DanBau_than", me)
    bpy.context.collection.objects.link(body)
    body.data.materials.append(wood)
    parts.append(body)
    # dây đàn chạy dọc mặt đàn
    bpy.ops.mesh.primitive_cylinder_add(radius=0.002, depth=1.08, location=(0, 0, h + 0.004), rotation=(0, math.pi / 2, 0))
    prim(None, metal, parts)
    # cần đàn mảnh nhô lên ở đầu rộng, kèm vỏ quả bầu
    bpy.ops.mesh.primitive_cylinder_add(radius=0.008, depth=0.5, location=(-L / 2 + 0.05, 0, h + 0.2), rotation=(0, math.radians(18), 0))
    prim(None, wood, parts)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=(-L / 2 + 0.2, 0, h + 0.03), scale=(1, 1, 0.7))
    prim(None, gourd, parts)
    export(parts, "dan-bau.glb")


def gom_bat_trang():
    reset()
    glaze = mat("men", (0.95, 0.93, 0.86, 1), 0.0, 0.2)
    blue = mat("men_lam", (0.1, 0.2, 0.55, 1), 0.0, 0.25)
    # bình: đế, thân phình, cổ thon, miệng loe
    prof = [(0.0, 0.0), (0.09, 0.0), (0.1, 0.02), (0.15, 0.12), (0.19, 0.28), (0.17, 0.42), (0.1, 0.54), (0.065, 0.62),
            (0.07, 0.72), (0.1, 0.78), (0.095, 0.79), (0.06, 0.74), (0.05, 0.62), (0.0, 0.62)]
    vase = revolve("Gom_binh", prof, 64)
    vase.data.materials.append(glaze)
    parts = [vase]
    # các dải màu lam quanh thân và cổ (diễn họa, không phải hoa văn thật)
    for z, r in ((0.20, 0.178), (0.34, 0.186), (0.46, 0.14)):
        parts.append(revolve("dai", [(r - 0.004, z - 0.012), (r + 0.002, z - 0.012), (r + 0.002, z + 0.012), (r - 0.004, z + 0.012)], 64))
        parts[-1].data.materials.append(blue)
    export(parts, "gom-bat-trang.glb")


def thuyen_thung():
    reset()
    bamboo = mat("tre", (0.55, 0.38, 0.2, 1), 0.0, 0.8)
    tar = mat("dau", (0.12, 0.08, 0.05, 1), 0.0, 0.6)
    # thuyền tròn đan tre, quét dầu: đáy tròn, thành loe, miệng có vành
    prof = [(0.0, 0.0), (0.35, 0.02), (0.60, 0.12), (0.76, 0.30), (0.82, 0.52), (0.84, 0.56), (0.80, 0.56),
            (0.78, 0.50), (0.72, 0.30), (0.56, 0.14), (0.0, 0.10)]
    hull = revolve("ThuyenThung", prof, 64)
    hull.data.materials.append(bamboo)
    parts = [hull]
    # vành miệng và các gờ nan đan quanh thân (diễn họa)
    rim = revolve("vanh", [(0.80, 0.545), (0.86, 0.545), (0.86, 0.585), (0.80, 0.585)], 64)
    rim.data.materials.append(tar)
    parts.append(rim)
    for z, r in ((0.22, 0.70), (0.34, 0.78), (0.45, 0.815)):
        g = revolve("gờ", [(r - 0.01, z - 0.012), (r + 0.012, z - 0.012), (r + 0.012, z + 0.012), (r - 0.01, z + 0.012)], 64)
        g.data.materials.append(tar)
        parts.append(g)
    # mái chèo gác ngang miệng thuyền
    bpy.ops.mesh.primitive_cylinder_add(radius=0.018, depth=1.6, location=(0.1, 0.0, 0.66), rotation=(0, math.pi / 2, 0))
    prim(None, bamboo, parts)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0.98, 0.0, 0.66), scale=(0.3, 0.14, 0.015))
    prim(None, bamboo, parts)
    export(parts, "thuyen-thung.glb")


trong_dong()
non_la()
ao_dai()
dan_bau()
gom_bat_trang()
thuyen_thung()
print("xong ->", OUT)
