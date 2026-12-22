"""Build a Dong Son bronze drum (PROVISIONAL decoration, not an archaeological scan).

Run headless:
  /Applications/Blender.app/Contents/MacOS/Blender --background --python \
    blender/build_dong_son_drum.py

Writes:
  blender/ART-01_Dong_Son_Drum.blend
  exports/dong-son-drum.glb

All proportions and motifs come from the CONFIG dict below. Change the dict and
re-run. Objects whose name starts with PROVISIONAL_ are stylised stand-ins,
not citations of a specific museum piece.
"""

import bpy
import bmesh
import math
import os
import sys
from pathlib import Path
from mathutils import Vector, Matrix

# ---------------------------------------------------------------------------
# CONFIG
# ---------------------------------------------------------------------------
CONFIG = {
    # overall drum (metres) — Heger-I-ish silhouette
    "R_top":          0.30,   # tympanum rim outer radius
    "wall":           0.010,  # wall thickness (solidify)
    "head_thickness": 0.012,
    "height":         0.46,

    # lathe resolution
    "lathe_segments": 96,
    "profile_steps":  40,

    # decorative bands on the tympanum (head) — list of (radius_fraction, width_m)
    "head_bands": [
        (0.18, 0.008),
        (0.32, 0.006),
        (0.46, 0.010),
        (0.60, 0.006),
        (0.74, 0.012),
        (0.88, 0.006),
    ],

    # chevron relief rings (radius_fraction, count, bump_height_m)
    "chevron_rings": [
        (0.40, 36, 0.004),
        (0.68, 48, 0.0035),
        (0.82, 60, 0.003),
    ],

    # central sun motif
    "sun_rays":       12,     # provisional; period examples vary (8–16)
    "sun_outer_frac": 0.14,
    "sun_inner_frac": 0.055,
    "sun_boss_frac":  0.038,
    "sun_height":     0.006,
    "sun_dart_frac":  0.085,  # length of small inter-ray darts

    # richer concentric motif rings on the tympanum head
    # (radius_fraction, motif_kind, count, scale_hint)
    "head_motif_rings": [
        (0.25, "dash",    80, 0.012),   # hạt gạo
        (0.39, "coin",    24, 0.022),   # đồng tiền (double-circle)
        (0.53, "bird",    18, 0.038),   # chim Lạc
        (0.67, "dash",   120, 0.010),
        (0.82, "coin",    36, 0.018),
    ],

    # Shoulder frieze: a ring of flying Lạc birds wrapping the drum shoulder.
    # z_frac is a fraction of total height from the top (so 0.15 = just below
    # the shoulder bulge). r_frac is a hint; actual radius is sampled.
    "shoulder_bird_frieze": {
        "z_frac":      0.15,
        "count":       20,
        "bird_len":    0.055,
        "bird_height": 0.030,
        "raise":       0.003,
    },
    # Foot bird frieze
    "foot_bird_frieze": {
        "z_frac":      0.90,
        "count":       22,
        "bird_len":    0.055,
        "bird_height": 0.028,
        "raise":       0.003,
    },
    # Other body friezes, going top-to-bottom.
    # kind ∈ {sawtooth, coin, spiral, boat, longhouse}. (kind, z_frac, count, scale, raise)
    "body_friezes": [
        ("spiral",    0.26, 14, 0.055, 0.0025),  # ốc kép (double spiral meander)
        ("sawtooth",  0.40, 72, 0.012, 0.0025),  # răng cưa
        ("boat",      0.52, 12, 0.095, 0.003),   # thuyền + rowers
        ("coin",      0.68, 28, 0.022, 0.0025),  # đồng tiền
        ("longhouse", 0.80, 10, 0.110, 0.003),   # nhà sàn + dancers
    ],

    # provisional cardinal frog figurines on the rim
    "frogs": 4,
    "frog_scale": 0.028,

    # scene
    "render_engine": "CYCLES",
}

# ---------------------------------------------------------------------------
# PATHS
# ---------------------------------------------------------------------------
PROJECT = Path(__file__).resolve().parent.parent
BLEND_PATH = PROJECT / "blender" / "ART-01_Dong_Son_Drum.blend"
GLB_PATH   = PROJECT / "exports" / "dong-son-drum.glb"
REF_DIR    = PROJECT / "references"

# ---------------------------------------------------------------------------
# Scene prep
# ---------------------------------------------------------------------------
def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"
    bpy.context.scene.unit_settings.length_unit = "METERS"
    bpy.context.scene.render.engine = CONFIG["render_engine"]

def make_collection(name, parent=None):
    coll = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(coll)
    return coll

def link(obj, coll):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)

# ---------------------------------------------------------------------------
# Materials
# ---------------------------------------------------------------------------
def _set(node, key, value):
    sock = node.inputs.get(key)
    if sock is not None:
        sock.default_value = value

def make_material(name, base_rgba, metallic, roughness, coat=0.0, coat_rough=0.3):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    _set(bsdf, "Base Color", base_rgba)
    _set(bsdf, "Metallic", metallic)
    _set(bsdf, "Roughness", roughness)
    _set(bsdf, "Coat Weight", coat)
    _set(bsdf, "Coat Roughness", coat_rough)
    nt.links.new(bsdf.outputs[0], out.inputs[0])
    out.location = (320, 0)
    bsdf.location = (0, 0)
    return mat

def build_materials():
    mats = {
        "bronze":  make_material(
            "M_DongSon_Bronze",
            (0.58, 0.42, 0.22, 1.0), 1.0, 0.35, coat=0.15, coat_rough=0.25),
        "recess":  make_material(
            "M_Bronze_Dark_Recess",
            (0.22, 0.15, 0.08, 1.0), 1.0, 0.60),
        "patina":  make_material(
            "M_Bronze_Patina",
            (0.28, 0.45, 0.38, 1.0), 0.4, 0.75),
    }
    return mats

def assign(obj, mat):
    if obj.data is None or not hasattr(obj.data, "materials"):
        return
    if obj.data.materials:
        obj.data.materials[0] = mat
    else:
        obj.data.materials.append(mat)

# ---------------------------------------------------------------------------
# Profile (lathe silhouette)
# ---------------------------------------------------------------------------
def _smoothstep(a, b, t):
    t = max(0.0, min(1.0, t))
    t = t * t * (3 - 2 * t)
    return a + (b - a) * t

_PROFILE_KEYS = [
    (0.000, 1.00), (0.015, 0.985), (0.060, 1.02),
    (0.200, 0.95), (0.350, 0.86), (0.500, 0.80),
    (0.720, 0.86), (0.900, 0.96), (1.000, 1.00),
]

def r_at_z_frac(cfg, u):
    """Sample the drum outer radius at a given vertical fraction u (0=top, 1=bottom)."""
    for k in range(len(_PROFILE_KEYS) - 1):
        z0, r0 = _PROFILE_KEYS[k]
        z1, r1 = _PROFILE_KEYS[k + 1]
        if z0 <= u <= z1 or k == len(_PROFILE_KEYS) - 2:
            tt = (u - z0) / (z1 - z0) if z1 > z0 else 0.0
            return _smoothstep(r0, r1, tt) * cfg["R_top"]
    return cfg["R_top"]

def drum_profile(cfg):
    """Return a list of (r, z) outer-wall points from top to bottom."""
    R = cfg["R_top"]
    H = cfg["height"]
    steps = cfg["profile_steps"]
    return [(r_at_z_frac(cfg, i / steps), -(i / steps) * H)
            for i in range(steps + 1)]

# ---------------------------------------------------------------------------
# Body
# ---------------------------------------------------------------------------
def build_body(cfg, coll, mat_bronze):
    pts = drum_profile(cfg)
    mesh = bpy.data.meshes.new("Body_Mesh")
    obj = bpy.data.objects.new("Drum_Body", mesh)
    bpy.context.scene.collection.objects.link(obj)

    bm = bmesh.new()
    # profile as a vertical chain of verts (at theta=0)
    verts = [bm.verts.new((r, 0.0, z)) for (r, z) in pts]
    edges = [bm.edges.new((verts[i], verts[i + 1])) for i in range(len(verts) - 1)]

    bmesh.ops.spin(
        bm,
        geom=edges,
        cent=(0, 0, 0),
        axis=(0, 0, 1),
        dvec=(0, 0, 0),
        angle=math.radians(360.0),
        steps=cfg["lathe_segments"],
        use_duplicate=False,
    )
    # merge the seam
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    # wall thickness + smooth shade
    link(obj, coll)
    assign(obj, mat_bronze)

    sol = obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = -cfg["wall"]   # inward
    sol.offset = 1.0

    bev = obj.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.0015
    bev.segments = 2
    bev.limit_method = "ANGLE"
    bev.angle_limit = math.radians(35)

    for p in obj.data.polygons:
        p.use_smooth = True
    return obj

# ---------------------------------------------------------------------------
# Head (tympanum)
# ---------------------------------------------------------------------------
def build_head(cfg, coll, mat_bronze):
    R = cfg["R_top"]
    t = cfg["head_thickness"]

    mesh = bpy.data.meshes.new("Head_Mesh")
    obj = bpy.data.objects.new("Drum_Head", mesh)
    bpy.context.scene.collection.objects.link(obj)

    bm = bmesh.new()
    segs = cfg["lathe_segments"]
    rings = 24
    # slightly domed disc: z = dome * (1 - (r/R)^2)
    dome = 0.012
    verts_grid = []
    for ri in range(rings + 1):
        r = R * (ri / rings)
        z = dome * (1 - (r / R) ** 2) if R > 0 else 0
        ring = []
        for s in range(segs):
            a = 2 * math.pi * s / segs
            ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        verts_grid.append(ring)

    # faces (skip degenerate centre ring at ri=0)
    for ri in range(rings):
        for s in range(segs):
            s2 = (s + 1) % segs
            a = verts_grid[ri][s]
            b = verts_grid[ri][s2]
            c = verts_grid[ri + 1][s2]
            d = verts_grid[ri + 1][s]
            if ri == 0:
                # fan centre: all first-ring verts coincide at origin — fix by welding later
                bm.faces.new((a, c, d))
            else:
                bm.faces.new((a, b, c, d))

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    link(obj, coll)
    assign(obj, mat_bronze)

    sol = obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = t
    sol.offset = -1.0  # thickness below the visible top

    bev = obj.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.0012
    bev.segments = 2
    bev.limit_method = "ANGLE"
    bev.angle_limit = math.radians(35)

    for p in obj.data.polygons:
        p.use_smooth = True
    return obj

# ---------------------------------------------------------------------------
# Thin raised ring (used for decorative bands)
# ---------------------------------------------------------------------------
def build_ring(name, radius, z, width, height, coll, mat, segs=96):
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()
    inner = radius - width / 2
    outer = radius + width / 2
    verts_bot_in, verts_bot_out, verts_top_in, verts_top_out = [], [], [], []
    for s in range(segs):
        a = 2 * math.pi * s / segs
        ca, sa = math.cos(a), math.sin(a)
        verts_bot_in.append(bm.verts.new((inner * ca, inner * sa, z)))
        verts_bot_out.append(bm.verts.new((outer * ca, outer * sa, z)))
        verts_top_in.append(bm.verts.new((inner * ca, inner * sa, z + height)))
        verts_top_out.append(bm.verts.new((outer * ca, outer * sa, z + height)))
    for s in range(segs):
        s2 = (s + 1) % segs
        # top
        bm.faces.new((verts_top_in[s], verts_top_out[s], verts_top_out[s2], verts_top_in[s2]))
        # outer side
        bm.faces.new((verts_bot_out[s], verts_bot_out[s2], verts_top_out[s2], verts_top_out[s]))
        # inner side
        bm.faces.new((verts_top_in[s], verts_top_in[s2], verts_bot_in[s2], verts_bot_in[s]))
        # bottom (optional, keeps mesh manifold)
        bm.faces.new((verts_bot_in[s], verts_bot_in[s2], verts_bot_out[s2], verts_bot_out[s]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    link(obj, coll)
    assign(obj, mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj

# ---------------------------------------------------------------------------
# Sun motif (central star)
# ---------------------------------------------------------------------------
def build_sun(cfg, z_top, coll, mat):
    R = cfg["R_top"]
    outer = R * cfg["sun_outer_frac"]
    inner = R * cfg["sun_inner_frac"]
    boss  = R * cfg["sun_boss_frac"]
    h     = cfg["sun_height"]
    rays  = cfg["sun_rays"]

    mesh = bpy.data.meshes.new("PROVISIONAL_Sun_Mesh")
    obj = bpy.data.objects.new("PROVISIONAL_Sun_" + str(rays) + "_rays", mesh)
    bpy.context.scene.collection.objects.link(obj)

    bm = bmesh.new()
    # star polygon: alternate outer/inner points, 2*rays verts, fanned from centre.
    n = rays * 2
    bot_ring = []
    top_ring = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = outer if i % 2 == 0 else inner
        bot_ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z_top)))
        top_ring.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z_top + h)))
    centre_top = bm.verts.new((0, 0, z_top + h))
    centre_bot = bm.verts.new((0, 0, z_top))
    for i in range(n):
        j = (i + 1) % n
        # top fan
        bm.faces.new((centre_top, top_ring[i], top_ring[j]))
        # outer skirt
        bm.faces.new((bot_ring[i], bot_ring[j], top_ring[j], top_ring[i]))
        # base
        bm.faces.new((centre_bot, bot_ring[j], bot_ring[i]))

    # Central boss (a small raised disc)
    boss_segs = 32
    boss_ring_bot = []
    boss_ring_top = []
    boss_h = h * 1.8
    for s in range(boss_segs):
        a = 2 * math.pi * s / boss_segs
        boss_ring_bot.append(bm.verts.new((boss * math.cos(a), boss * math.sin(a), z_top + h)))
        boss_ring_top.append(bm.verts.new((boss * math.cos(a), boss * math.sin(a), z_top + boss_h)))
    boss_top_centre = bm.verts.new((0, 0, z_top + boss_h))
    for s in range(boss_segs):
        s2 = (s + 1) % boss_segs
        bm.faces.new((boss_ring_bot[s], boss_ring_bot[s2], boss_ring_top[s2], boss_ring_top[s]))
        bm.faces.new((boss_top_centre, boss_ring_top[s], boss_ring_top[s2]))

    # Inter-ray darts (small secondary triangles between main rays) —
    # classic Dong Son sun ornament.
    dart_len = R * cfg["sun_dart_frac"]
    dart_h = h * 0.6
    for k in range(rays):
        a_mid = 2 * math.pi * (k + 0.5) / rays
        a_half = math.pi / rays * 0.3  # dart base half-width
        base_r = inner * 0.9
        tip_r  = dart_len
        v_tip = bm.verts.new((tip_r * math.cos(a_mid),
                              tip_r * math.sin(a_mid), z_top + dart_h))
        v_bl = bm.verts.new((base_r * math.cos(a_mid - a_half),
                             base_r * math.sin(a_mid - a_half), z_top))
        v_br = bm.verts.new((base_r * math.cos(a_mid + a_half),
                             base_r * math.sin(a_mid + a_half), z_top))
        bm.faces.new((v_bl, v_br, v_tip))

    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()

    link(obj, coll)
    assign(obj, mat)
    bev = obj.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.0006
    bev.segments = 2
    bev.limit_method = "ANGLE"
    bev.angle_limit = math.radians(30)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj

# ---------------------------------------------------------------------------
# Rice-grain / dash ring (hạt gạo)
# ---------------------------------------------------------------------------
def build_dash_ring(name, big_r, z, count, dash_len, dash_width, height, coll, mat):
    """Small radial ticks around a circle (hạt gạo pattern)."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()
    for i in range(count):
        a = 2 * math.pi * i / count
        ca, sa = math.cos(a), math.sin(a)
        rx, ry = ca, sa          # radial outward
        tx, ty = -sa, ca          # tangent
        cx, cy = big_r * ca, big_r * sa
        # tiny rectangular bump oriented radially
        hl = dash_len / 2
        hw = dash_width / 2
        corners = [
            (cx + rx * hl - tx * hw, cy + ry * hl - ty * hw),
            (cx + rx * hl + tx * hw, cy + ry * hl + ty * hw),
            (cx - rx * hl + tx * hw, cy - ry * hl + ty * hw),
            (cx - rx * hl - tx * hw, cy - ry * hl - ty * hw),
        ]
        vb = [bm.verts.new((x, y, z)) for (x, y) in corners]
        vt = [bm.verts.new((x, y, z + height)) for (x, y) in corners]
        bm.faces.new(vt)                              # top
        bm.faces.new(list(reversed(vb)))              # bottom
        for j in range(4):
            k = (j + 1) % 4
            bm.faces.new((vb[j], vb[k], vt[k], vt[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    link(obj, coll)
    assign(obj, mat)
    return obj

# ---------------------------------------------------------------------------
# Double-circle / coin ring (đồng tiền)
# ---------------------------------------------------------------------------
def build_coin_ring(name, big_r, z, count, coin_r, height, coll, mat):
    """Small raised rings each with a central boss ('đồng tiền' motif)."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()
    segs = 16
    boss_r = coin_r * 0.35
    rim_w  = coin_r * 0.25  # rim width
    for i in range(count):
        a = 2 * math.pi * i / count
        cx, cy = big_r * math.cos(a), big_r * math.sin(a)
        # outer rim (annulus) — build two rings of verts, top and bottom
        inner = coin_r - rim_w
        outer = coin_r
        v_bot_in, v_bot_out, v_top_in, v_top_out = [], [], [], []
        for s in range(segs):
            aa = 2 * math.pi * s / segs
            ca, sa = math.cos(aa), math.sin(aa)
            v_bot_in.append(bm.verts.new((cx + inner * ca, cy + inner * sa, z)))
            v_bot_out.append(bm.verts.new((cx + outer * ca, cy + outer * sa, z)))
            v_top_in.append(bm.verts.new((cx + inner * ca, cy + inner * sa, z + height)))
            v_top_out.append(bm.verts.new((cx + outer * ca, cy + outer * sa, z + height)))
        for s in range(segs):
            s2 = (s + 1) % segs
            # top annulus
            bm.faces.new((v_top_in[s], v_top_out[s], v_top_out[s2], v_top_in[s2]))
            # outer side
            bm.faces.new((v_bot_out[s], v_bot_out[s2], v_top_out[s2], v_top_out[s]))
            # inner side
            bm.faces.new((v_top_in[s], v_top_in[s2], v_bot_in[s2], v_bot_in[s]))
        # central boss (small dome)
        boss_segs = 12
        boss_ring_bot, boss_ring_top = [], []
        for s in range(boss_segs):
            aa = 2 * math.pi * s / boss_segs
            ca, sa = math.cos(aa), math.sin(aa)
            boss_ring_bot.append(bm.verts.new((cx + boss_r * ca, cy + boss_r * sa, z)))
            boss_ring_top.append(bm.verts.new((cx + boss_r * ca, cy + boss_r * sa, z + height * 0.9)))
        centre = bm.verts.new((cx, cy, z + height * 1.3))
        for s in range(boss_segs):
            s2 = (s + 1) % boss_segs
            bm.faces.new((boss_ring_bot[s], boss_ring_bot[s2], boss_ring_top[s2], boss_ring_top[s]))
            bm.faces.new((centre, boss_ring_top[s], boss_ring_top[s2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    link(obj, coll)
    assign(obj, mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj

# ---------------------------------------------------------------------------
# Flying-bird frieze (schematic chim Lạc silhouette)
# ---------------------------------------------------------------------------
def build_bird_ring(name, big_r, z, count, bird_len, height, coll, mat):
    """Schematic Lạc-bird silhouettes flying tangentially around the drum.
    Each bird = kite body + swept wings, raised as a flat relief."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()
    wing_span = bird_len * 0.95
    for i in range(count):
        a = 2 * math.pi * i / count
        ca, sa = math.cos(a), math.sin(a)
        tx, ty = -sa, ca          # tangent (flight direction)
        rx, ry = ca, sa           # radial outward
        cx, cy = big_r * ca, big_r * sa
        # local coords: tx = flight forward, rx = outward (across wings)
        def L(fwd, side):
            return (cx + tx * fwd + rx * side, cy + ty * fwd + ry * side)
        # 6-vertex silhouette: beak, long neck, body-tail, wing_out, wing_in
        beak    = L(+bird_len * 0.55, 0.0)
        neck    = L(+bird_len * 0.25, 0.0)
        body    = L(-bird_len * 0.05, 0.0)
        tail    = L(-bird_len * 0.55, 0.0)
        wing_out = L(-bird_len * 0.05, +wing_span * 0.55)
        wing_in  = L(-bird_len * 0.05, -wing_span * 0.55)
        wing_tip_out = L(-bird_len * 0.35, +wing_span * 0.50)
        wing_tip_in  = L(-bird_len * 0.35, -wing_span * 0.50)

        def vpair(xy):
            vb = bm.verts.new((xy[0], xy[1], z))
            vt = bm.verts.new((xy[0], xy[1], z + height))
            return vb, vt

        vb_beak, vt_beak = vpair(beak)
        vb_neck, vt_neck = vpair(neck)
        vb_body, vt_body = vpair(body)
        vb_tail, vt_tail = vpair(tail)
        vb_wo,   vt_wo   = vpair(wing_out)
        vb_wi,   vt_wi   = vpair(wing_in)
        vb_wto,  vt_wto  = vpair(wing_tip_out)
        vb_wti,  vt_wti  = vpair(wing_tip_in)

        tops = [
            (vt_beak, vt_neck, vt_body),
            (vt_body, vt_wo, vt_wto),
            (vt_body, vt_wto, vt_tail),
            (vt_body, vt_tail, vt_wti),
            (vt_body, vt_wti, vt_wi),
        ]
        for tri in tops:
            bm.faces.new(tri)
        # mirror bottoms with reversed winding
        bots = [
            (vb_body, vb_neck, vb_beak),
            (vb_wto, vb_wo, vb_body),
            (vb_tail, vb_wto, vb_body),
            (vb_wti, vb_tail, vb_body),
            (vb_wi, vb_wti, vb_body),
        ]
        for tri in bots:
            bm.faces.new(tri)
        # thin side walls around the full outline
        outline = [
            (vb_beak, vt_beak), (vb_neck, vt_neck),
            (vb_wi, vt_wi), (vb_wti, vt_wti),
            (vb_tail, vt_tail),
            (vb_wto, vt_wto), (vb_wo, vt_wo),
            (vb_beak, vt_beak),  # close loop
        ]
        for j in range(len(outline) - 1):
            b0, t0 = outline[j]
            b1, t1 = outline[j + 1]
            try:
                bm.faces.new((b0, b1, t1, t0))
            except ValueError:
                pass  # duplicate face in a tight outline — skip quietly
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    link(obj, coll)
    assign(obj, mat)
    return obj

# ---------------------------------------------------------------------------
# Bird frieze on the body wall (shoulder band — chim Lạc bay quanh vai trống)
# ---------------------------------------------------------------------------
def build_bird_frieze_wall(name, big_r, z_mid, count,
                           bird_len, bird_height, raise_h, coll, mat):
    """Lạc-bird silhouettes flying tangentially around the drum body, as a
    raised relief on a vertical-ish surface. Silhouette lies in the
    tangent-Z plane; raise_h is the outward (radial) relief height."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()
    wing_span = bird_height * 0.95
    for i in range(count):
        a = 2 * math.pi * i / count
        ca, sa = math.cos(a), math.sin(a)
        tx, ty = -sa, ca           # tangent = flight direction
        nx, ny = ca, sa            # outward normal (radial)
        cx, cy = big_r * ca, big_r * sa
        def L(fwd, up):
            return (cx + tx * fwd, cy + ty * fwd, z_mid + up)
        beak = L(+bird_len * 0.55, 0.0)
        neck = L(+bird_len * 0.25, 0.0)
        body = L(-bird_len * 0.05, 0.0)
        tail = L(-bird_len * 0.55, 0.0)
        wing_out = L(-bird_len * 0.05, +wing_span * 0.55)
        wing_in  = L(-bird_len * 0.05, -wing_span * 0.55)
        wing_tip_out = L(-bird_len * 0.35, +wing_span * 0.50)
        wing_tip_in  = L(-bird_len * 0.35, -wing_span * 0.50)
        def pair(xyz):
            vb = bm.verts.new(xyz)
            vt = bm.verts.new((xyz[0] + nx * raise_h,
                               xyz[1] + ny * raise_h,
                               xyz[2]))
            return vb, vt
        vb_beak, vt_beak = pair(beak)
        vb_neck, vt_neck = pair(neck)
        vb_body, vt_body = pair(body)
        vb_tail, vt_tail = pair(tail)
        vb_wo,   vt_wo   = pair(wing_out)
        vb_wi,   vt_wi   = pair(wing_in)
        vb_wto,  vt_wto  = pair(wing_tip_out)
        vb_wti,  vt_wti  = pair(wing_tip_in)
        tops = [
            (vt_beak, vt_neck, vt_body),
            (vt_body, vt_wo, vt_wto),
            (vt_body, vt_wto, vt_tail),
            (vt_body, vt_tail, vt_wti),
            (vt_body, vt_wti, vt_wi),
        ]
        for tri in tops:
            bm.faces.new(tri)
        # side walls around outline (no inner face — body is right behind)
        outline = [
            (vb_beak, vt_beak), (vb_neck, vt_neck),
            (vb_wi, vt_wi), (vb_wti, vt_wti),
            (vb_tail, vt_tail),
            (vb_wto, vt_wto), (vb_wo, vt_wo),
            (vb_beak, vt_beak),
        ]
        for j in range(len(outline) - 1):
            b0, t0 = outline[j]
            b1, t1 = outline[j + 1]
            try:
                bm.faces.new((b0, b1, t1, t0))
            except ValueError:
                pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    link(obj, coll)
    assign(obj, mat)
    return obj

# ---------------------------------------------------------------------------
# Sawtooth / răng cưa band on a body wall
# ---------------------------------------------------------------------------
def build_sawtooth_wall(name, big_r, z_base, count, tooth_h, raise_h, coll, mat):
    """Zigzag teeth around the body: triangles in the tangent-Z plane with
    apex pointing up. Raised radially outward by raise_h."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()
    circ = 2 * math.pi * big_r
    tooth_w = (circ / count) * 0.95
    for i in range(count):
        a = 2 * math.pi * i / count
        ca, sa = math.cos(a), math.sin(a)
        tx, ty = -sa, ca      # tangent
        nx, ny = ca, sa       # outward normal
        cx, cy = big_r * ca, big_r * sa
        def P(fwd, up, out):
            return (cx + tx * fwd + nx * out,
                    cy + ty * fwd + ny * out,
                    z_base + up)
        # triangle: left_base, right_base, apex_up; two layers (on & raised)
        v_bl0 = bm.verts.new(P(-tooth_w / 2, 0, 0))
        v_br0 = bm.verts.new(P(+tooth_w / 2, 0, 0))
        v_ap0 = bm.verts.new(P(0, tooth_h, 0))
        v_bl1 = bm.verts.new(P(-tooth_w / 2, 0, raise_h))
        v_br1 = bm.verts.new(P(+tooth_w / 2, 0, raise_h))
        v_ap1 = bm.verts.new(P(0, tooth_h, raise_h))
        # outer face (triangle), base face, three side quads
        bm.faces.new((v_bl1, v_br1, v_ap1))
        bm.faces.new((v_ap0, v_br0, v_bl0))
        bm.faces.new((v_bl0, v_br0, v_br1, v_bl1))  # base edge
        bm.faces.new((v_br0, v_ap0, v_ap1, v_br1))  # right slope
        bm.faces.new((v_ap0, v_bl0, v_bl1, v_ap1))  # left slope
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    link(obj, coll)
    assign(obj, mat)
    return obj

# ---------------------------------------------------------------------------
# Coin / đồng tiền band on a body wall
# ---------------------------------------------------------------------------
def build_coin_frieze_wall(name, big_r, z_mid, count, coin_r, raise_h, coll, mat):
    """Small 'coin' motifs around the body (ring + central dot), lying in the
    tangent-Z plane, raised outward."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()
    segs = 16
    inner = coin_r * 0.65
    boss_r = coin_r * 0.35
    for i in range(count):
        a = 2 * math.pi * i / count
        ca, sa = math.cos(a), math.sin(a)
        tx, ty = -sa, ca
        nx, ny = ca, sa
        cx, cy = big_r * ca, big_r * sa
        # ring vertices in tangent-Z plane
        def ring(radius, raise_out):
            verts = []
            for s in range(segs):
                aa = 2 * math.pi * s / segs
                dx, dy = math.cos(aa) * radius, math.sin(aa) * radius
                verts.append(bm.verts.new((
                    cx + tx * dx + nx * raise_out,
                    cy + ty * dx + ny * raise_out,
                    z_mid + dy)))
            return verts
        in_b  = ring(inner, 0)
        out_b = ring(coin_r, 0)
        in_t  = ring(inner, raise_h)
        out_t = ring(coin_r, raise_h)
        for s in range(segs):
            s2 = (s + 1) % segs
            # outer annulus top (facing out)
            bm.faces.new((in_t[s], out_t[s], out_t[s2], in_t[s2]))
            # rim outer side
            bm.faces.new((out_b[s], out_b[s2], out_t[s2], out_t[s]))
            # rim inner side
            bm.faces.new((in_t[s], in_t[s2], in_b[s2], in_b[s]))
        # central boss — small cap in tangent-Z plane
        boss_segs = 12
        boss_b = []
        boss_t = []
        for s in range(boss_segs):
            aa = 2 * math.pi * s / boss_segs
            dx, dy = math.cos(aa) * boss_r, math.sin(aa) * boss_r
            boss_b.append(bm.verts.new((
                cx + tx * dx, cy + ty * dx, z_mid + dy)))
            boss_t.append(bm.verts.new((
                cx + tx * dx + nx * raise_h * 0.9,
                cy + ty * dx + ny * raise_h * 0.9,
                z_mid + dy)))
        centre = bm.verts.new((
            cx + nx * raise_h * 1.4,
            cy + ny * raise_h * 1.4,
            z_mid))
        for s in range(boss_segs):
            s2 = (s + 1) % boss_segs
            bm.faces.new((boss_b[s], boss_b[s2], boss_t[s2], boss_t[s]))
            bm.faces.new((centre, boss_t[s], boss_t[s2]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    link(obj, coll)
    assign(obj, mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj

# ---------------------------------------------------------------------------
# Helper: build a raised silhouette from 2D (fwd, up) triangles on a body wall
# ---------------------------------------------------------------------------
def _wall_silhouette(bm, big_r, angle, z_mid, triangles_2d, raise_h):
    """Given a list of 3-tuples of (fwd, up) in the local tangent-Z plane at
    angle around the drum body (big_r, z_mid), create the raised silhouette
    (triangles + side walls). Each input is one triangle's (fwd, up) corners."""
    ca, sa = math.cos(angle), math.sin(angle)
    tx, ty = -sa, ca            # tangent
    nx, ny = ca, sa             # outward normal
    cx, cy = big_r * ca, big_r * sa

    def P(fwd, up, out):
        return (cx + tx * fwd + nx * out,
                cy + ty * fwd + ny * out,
                z_mid + up)

    # Dedupe verts by 2D (fwd, up) so neighbouring triangles share them.
    cache_bot = {}
    cache_top = {}
    def vb(fwd, up):
        k = (round(fwd, 6), round(up, 6))
        if k not in cache_bot:
            cache_bot[k] = bm.verts.new(P(fwd, up, 0))
        return cache_bot[k]
    def vt(fwd, up):
        k = (round(fwd, 6), round(up, 6))
        if k not in cache_top:
            cache_top[k] = bm.verts.new(P(fwd, up, raise_h))
        return cache_top[k]

    outline_edges = set()  # unordered edges that appear only once = boundary
    for tri in triangles_2d:
        a_fu, b_fu, c_fu = tri
        va_t = vt(*a_fu); vb_t = vt(*b_fu); vc_t = vt(*c_fu)
        try:
            bm.faces.new((va_t, vb_t, vc_t))
        except ValueError:
            pass
        # track outline
        for e in ((a_fu, b_fu), (b_fu, c_fu), (c_fu, a_fu)):
            key = tuple(sorted((tuple(round(x, 6) for x in e[0]),
                                tuple(round(x, 6) for x in e[1]))))
            if key in outline_edges:
                outline_edges.discard(key)
            else:
                outline_edges.add(key)
    # side walls on outline edges only
    for key in outline_edges:
        (f0, u0), (f1, u1) = key
        v0b = vb(f0, u0); v1b = vb(f1, u1)
        v0t = vt(f0, u0); v1t = vt(f1, u1)
        try:
            bm.faces.new((v0b, v1b, v1t, v0t))
        except ValueError:
            pass

# ---------------------------------------------------------------------------
# Double spiral (ốc kép) frieze — raised meander strip
# ---------------------------------------------------------------------------
def build_spiral_wall(name, big_r, z_mid, count, unit_w, raise_h, coll, mat):
    """A band of double-spiral motifs. Each unit = two opposing archimedean
    spirals traced as a raised strip in the tangent-Z plane."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()
    strip_w = unit_w * 0.055
    spiral_r = unit_w * 0.22
    centre_off = unit_w * 0.22
    turns = 1.3
    n_samples = 20
    for i in range(count):
        a = 2 * math.pi * i / count
        # trace two spirals (back-to-back); for each, build triangle list
        triangles = []
        for sign in (-1, +1):
            path = []
            for s in range(n_samples + 1):
                t = (s / n_samples) * turns * 2 * math.pi
                r = spiral_r * (s / n_samples)
                # unit coords (fwd, up)
                px = sign * centre_off + r * math.cos(t) * sign
                py = r * math.sin(t)
                # local tangent along spiral (for perpendicular offset)
                # derivative of (r*cos t, r*sin t) wrt t with r = spiral_r * (s/n)
                drdt = spiral_r / (turns * 2 * math.pi)
                dx = (drdt * math.cos(t) - r * math.sin(t)) * sign
                dy = drdt * math.sin(t) + r * math.cos(t)
                L = math.hypot(dx, dy) or 1e-6
                perp_x = -dy / L * (strip_w / 2)
                perp_y =  dx / L * (strip_w / 2)
                path.append(((px - perp_x, py - perp_y),
                             (px + perp_x, py + perp_y)))
            for k in range(len(path) - 1):
                (a0, a1), (b0, b1) = path[k], path[k + 1]
                triangles.append((a0, a1, b1))
                triangles.append((a0, b1, b0))
        _wall_silhouette(bm, big_r, a, z_mid, triangles, raise_h)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    link(obj, coll)
    assign(obj, mat)
    return obj

# ---------------------------------------------------------------------------
# Boat + rowers frieze (thuyền + người chèo) — stylised silhouette
# ---------------------------------------------------------------------------
def build_boat_wall(name, big_r, z_mid, count, boat_len, raise_h, coll, mat,
                    n_rowers=4):
    """Stylised Dong Son war boat: curved hull, raised prow+stern,
    N standing rowers with feathered headdresses, paddles below."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()

    H = boat_len * 0.35  # overall vertical extent

    for i in range(count):
        a = 2 * math.pi * i / count
        tris = []

        # --- Hull: a crescent from a thin arc (flatten circle) ---
        hull_segs = 10
        hull_outer, hull_inner = [], []
        for s in range(hull_segs + 1):
            u = s / hull_segs
            ang = math.pi * (1 - u)   # π down to 0: left to right
            # outer (lower) boundary
            ox = math.cos(ang) * (boat_len / 2)
            oy = -math.sin(ang) * (H * 0.18) - H * 0.05
            hull_outer.append((ox, oy))
            # inner (upper deck) boundary — same x, raised y
            ix = ox
            iy = -math.sin(ang) * (H * 0.08) + H * 0.00
            hull_inner.append((ix, iy))
        for s in range(hull_segs):
            tris.append((hull_outer[s], hull_outer[s + 1], hull_inner[s + 1]))
            tris.append((hull_outer[s], hull_inner[s + 1], hull_inner[s]))

        # --- Prow (left, often bird-head terminal) ---
        prow_tip = (-boat_len * 0.55, H * 0.25)
        prow_base_u = (-boat_len * 0.50, H * 0.00)
        prow_base_l = (-boat_len * 0.50, -H * 0.10)
        tris.append((prow_tip, prow_base_u, prow_base_l))

        # --- Stern (right, raised terminal) ---
        stern_tip = (+boat_len * 0.55, H * 0.25)
        stern_base_u = (+boat_len * 0.50, H * 0.00)
        stern_base_l = (+boat_len * 0.50, -H * 0.10)
        tris.append((stern_tip, stern_base_l, stern_base_u))

        # --- Rowers: vertical bars standing on deck ---
        rower_w = boat_len * 0.04
        rower_h = H * 0.42
        rower_span = boat_len * 0.60
        for k in range(n_rowers):
            cx_local = -rower_span / 2 + rower_span * k / max(n_rowers - 1, 1)
            # body as a thin rectangle (2 triangles)
            bl = (cx_local - rower_w, 0.0)
            br = (cx_local + rower_w, 0.0)
            tl = (cx_local - rower_w, rower_h)
            tr = (cx_local + rower_w, rower_h)
            tris.append((bl, br, tr))
            tris.append((bl, tr, tl))
            # head: small triangle above
            head_top = (cx_local, rower_h + rower_w * 1.8)
            tris.append((tl, tr, head_top))
            # feather headdress: small forward-angled triangle
            feather_tip = (cx_local + rower_w * 2.5, rower_h + rower_w * 3.0)
            tris.append((head_top, tr, feather_tip))
            # paddle: angled line down to below the hull
            paddle_top = (cx_local + rower_w, rower_h * 0.2)
            paddle_mid = (cx_local + rower_w * 3, -H * 0.15)
            paddle_bot = (cx_local + rower_w * 4, -H * 0.18)
            tris.append((paddle_top, paddle_mid, paddle_bot))

        _wall_silhouette(bm, big_r, a, z_mid, tris, raise_h)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    link(obj, coll)
    assign(obj, mat)
    return obj

# ---------------------------------------------------------------------------
# Longhouse + dancers frieze (nhà sàn + nhảy múa) — stylised silhouette
# ---------------------------------------------------------------------------
def build_longhouse_wall(name, big_r, z_mid, count, unit_w, raise_h, coll, mat):
    """Stylised Dong Son longhouse on stilts with two dancing figures beside."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()

    H = unit_w * 0.32

    for i in range(count):
        a = 2 * math.pi * i / count
        tris = []

        # --- Longhouse in centre ---
        house_w = unit_w * 0.45
        floor_y = H * 0.20
        eave_y  = H * 0.55
        ridge_y = H * 0.95
        # Roof: concave "boat-shaped" curve (approximated with 2 triangles)
        roof_l = (-house_w / 2 - unit_w * 0.05, eave_y)
        roof_r = ( house_w / 2 + unit_w * 0.05, eave_y)
        roof_peak_l = (-house_w / 4, ridge_y)
        roof_peak_r = ( house_w / 4, ridge_y)
        tris.append((roof_l, roof_peak_l, roof_peak_r))
        tris.append((roof_l, roof_peak_r, roof_r))
        # Floor beam
        tris.append((roof_l, roof_r, (house_w / 2, floor_y)))
        tris.append((roof_l, (house_w / 2, floor_y), (-house_w / 2, floor_y)))
        # Stilts (2 posts)
        post_w = unit_w * 0.025
        for sx in (-house_w * 0.3, +house_w * 0.3):
            bl = (sx - post_w, 0)
            br = (sx + post_w, 0)
            tl = (sx - post_w, floor_y)
            tr = (sx + post_w, floor_y)
            tris.append((bl, br, tr))
            tris.append((bl, tr, tl))

        # --- Two dancing figures flanking the house ---
        dancer_w = unit_w * 0.025
        dancer_h = H * 0.55
        for side in (-1, +1):
            cx_local = side * (house_w / 2 + unit_w * 0.12)
            # body
            bl = (cx_local - dancer_w, 0)
            br = (cx_local + dancer_w, 0)
            tl = (cx_local - dancer_w, dancer_h)
            tr = (cx_local + dancer_w, dancer_h)
            tris.append((bl, br, tr))
            tris.append((bl, tr, tl))
            # head
            head_top = (cx_local, dancer_h + dancer_w * 2.2)
            tris.append((tl, tr, head_top))
            # feather headdress sweeping back (away from house)
            feather_tip = (cx_local - side * dancer_w * 3.0,
                           dancer_h + dancer_w * 3.5)
            tris.append((head_top, tr if side > 0 else tl, feather_tip))
            # arm raised (toward house)
            arm_shoulder = (cx_local + side * dancer_w, dancer_h * 0.85)
            arm_mid = (cx_local + side * dancer_w * 3, dancer_h * 1.05)
            arm_tip = (cx_local + side * dancer_w * 4.5, dancer_h * 0.95)
            tris.append((arm_shoulder, arm_mid, arm_tip))

        _wall_silhouette(bm, big_r, a, z_mid, tris, raise_h)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    link(obj, coll)
    assign(obj, mat)
    return obj

# ---------------------------------------------------------------------------
# Chevron relief band
# ---------------------------------------------------------------------------
def build_chevron_ring(name, radius, z, count, bump_h, coll, mat):
    """Count small chevron prisms around a circle at z."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bm = bmesh.new()

    width = 2 * math.pi * radius / count * 0.9  # tangential length of each chevron
    depth = width * 0.35                         # radial depth
    for i in range(count):
        a = 2 * math.pi * i / count
        ca, sa = math.cos(a), math.sin(a)
        tx, ty = -sa, ca  # tangent
        rx, ry = ca, sa   # radial outward
        cx = radius * ca
        cy = radius * sa

        # chevron apex points outward; base is tangential
        p_left  = Vector((cx + tx * (width / 2), cy + ty * (width / 2), z))
        p_right = Vector((cx - tx * (width / 2), cy - ty * (width / 2), z))
        p_apex  = Vector((cx + rx * depth,        cy + ry * depth,        z))
        # raise above surface by bump_h
        v_l_bot = bm.verts.new((p_left.x,  p_left.y,  z))
        v_r_bot = bm.verts.new((p_right.x, p_right.y, z))
        v_a_bot = bm.verts.new((p_apex.x,  p_apex.y,  z))
        v_l_top = bm.verts.new((p_left.x,  p_left.y,  z + bump_h))
        v_r_top = bm.verts.new((p_right.x, p_right.y, z + bump_h))
        v_a_top = bm.verts.new((p_apex.x,  p_apex.y,  z + bump_h))
        # top tri
        bm.faces.new((v_l_top, v_r_top, v_a_top))
        # bottom tri
        bm.faces.new((v_a_bot, v_r_bot, v_l_bot))
        # three side quads
        bm.faces.new((v_l_bot, v_r_bot, v_r_top, v_l_top))
        bm.faces.new((v_r_bot, v_a_bot, v_a_top, v_r_top))
        bm.faces.new((v_a_bot, v_l_bot, v_l_top, v_a_top))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(mesh)
    bm.free()
    link(obj, coll)
    assign(obj, mat)
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj

# ---------------------------------------------------------------------------
# Provisional frog figurine (very blocky placeholder)
# ---------------------------------------------------------------------------
def build_frog(name, location, scale, coll, mat):
    """Blocky stand-in. Replace with a sculpt when a reference is picked."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=location)
    body = bpy.context.active_object
    body.name = name + "_body"
    body.scale = (scale * 1.4, scale, scale * 0.6)
    link(body, coll)
    assign(body, mat)

    parts = [body]
    # head
    bpy.ops.mesh.primitive_uv_sphere_add(radius=scale * 0.55,
                                         location=(location[0] + scale * 1.1,
                                                   location[1],
                                                   location[2] + scale * 0.35))
    head = bpy.context.active_object
    head.name = name + "_head"
    link(head, coll)
    assign(head, mat)
    parts.append(head)

    # four little legs
    for sx, sy in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
        bpy.ops.mesh.primitive_cube_add(
            size=1.0,
            location=(location[0] + sx * scale * 0.6,
                      location[1] + sy * scale * 0.6,
                      location[2] - scale * 0.2))
        leg = bpy.context.active_object
        leg.name = name + f"_leg_{sx}_{sy}"
        leg.scale = (scale * 0.25, scale * 0.25, scale * 0.35)
        link(leg, coll)
        assign(leg, mat)
        parts.append(leg)

    for p in parts:
        for poly in p.data.polygons:
            poly.use_smooth = True
    return parts

# ---------------------------------------------------------------------------
# Ground plane (Cycles shadow catcher)
# ---------------------------------------------------------------------------
def build_ground_plane(cfg, coll):
    """Neutral plane under the foot. In Cycles it acts as a shadow catcher
    (invisible body, keeps only the cast shadow). In GLB it renders as a
    plain grey floor — fine for 3D viewers."""
    H = cfg["height"]
    bpy.ops.mesh.primitive_plane_add(size=3.0, location=(0, 0, -H - 0.002))
    plane = bpy.context.active_object
    plane.name = "Ground_Plane"
    link(plane, coll)
    # Material (neutral mid-grey, non-metallic)
    mat = bpy.data.materials.new("M_Ground")
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    if bsdf:
        _set(bsdf, "Base Color", (0.12, 0.12, 0.13, 1.0))
        _set(bsdf, "Roughness", 0.9)
        _set(bsdf, "Metallic", 0.0)
    assign(plane, mat)
    # Cycles shadow-catcher flag (Blender 4.x+)
    try:
        plane.is_shadow_catcher = True
    except AttributeError:
        pass
    return plane

# ---------------------------------------------------------------------------
# Camera + lights (museum-style)
# ---------------------------------------------------------------------------
def setup_camera_and_lights(cfg):
    H = cfg["height"]
    R = cfg["R_top"]

    # Camera
    cam_data = bpy.data.cameras.new("Cam")
    cam_data.lens = 70
    cam = bpy.data.objects.new("Camera", cam_data)
    bpy.context.scene.collection.objects.link(cam)
    cam.location = (R * 3.1, -R * 3.4, H * 0.6)
    direction = Vector((0, 0, -H * 0.35)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = cam

    # Key
    key_data = bpy.data.lights.new("Key", "AREA")
    key_data.energy = 400
    key_data.size = 1.5
    key_data.color = (1.0, 0.95, 0.88)
    key = bpy.data.objects.new("Light_Key", key_data)
    bpy.context.scene.collection.objects.link(key)
    key.location = (R * 2.0, -R * 2.5, H * 2.2)
    key.rotation_euler = (Vector((0, 0, 0)) - key.location).to_track_quat("-Z", "Y").to_euler()

    # Fill
    fill_data = bpy.data.lights.new("Fill", "AREA")
    fill_data.energy = 120
    fill_data.size = 2.0
    fill_data.color = (0.85, 0.9, 1.0)
    fill = bpy.data.objects.new("Light_Fill", fill_data)
    bpy.context.scene.collection.objects.link(fill)
    fill.location = (-R * 3.0, -R * 1.5, H * 1.0)
    fill.rotation_euler = (Vector((0, 0, 0)) - fill.location).to_track_quat("-Z", "Y").to_euler()

    # Rim
    rim_data = bpy.data.lights.new("Rim", "AREA")
    rim_data.energy = 200
    rim_data.size = 1.0
    rim_data.color = (1.0, 0.85, 0.7)
    rim = bpy.data.objects.new("Light_Rim", rim_data)
    bpy.context.scene.collection.objects.link(rim)
    rim.location = (0.0, R * 3.0, H * 0.4)
    rim.rotation_euler = (Vector((0, 0, 0)) - rim.location).to_track_quat("-Z", "Y").to_euler()

    # Neutral backdrop (world)
    world = bpy.data.worlds.new("World_Museum")
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    if bg is not None:
        bg.inputs[0].default_value = (0.12, 0.12, 0.13, 1.0)
        bg.inputs[1].default_value = 0.5
    bpy.context.scene.world = world

# ---------------------------------------------------------------------------
# QC + export
# ---------------------------------------------------------------------------
def inventory():
    info = {}
    total_polys = 0
    for obj in bpy.data.objects:
        if obj.type != "MESH":
            info[obj.name] = {"type": obj.type}
            continue
        dims = tuple(round(d, 4) for d in obj.dimensions)
        polys = len(obj.data.polygons)
        total_polys += polys
        info[obj.name] = {
            "type": "MESH",
            "dims_m": dims,
            "polys": polys,
            "materials": [m.name if m else None for m in obj.data.materials],
            "modifiers": [m.type for m in obj.modifiers],
        }
    return info, total_polys

def export_all():
    BLEND_PATH.parent.mkdir(parents=True, exist_ok=True)
    GLB_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    # Best-effort GLB export; arg names shift between Blender versions.
    try:
        bpy.ops.export_scene.gltf(
            filepath=str(GLB_PATH),
            export_format="GLB",
            export_apply=True,
            export_materials="EXPORT",
            export_yup=True,
        )
    except TypeError:
        bpy.ops.export_scene.gltf(
            filepath=str(GLB_PATH),
            export_format="GLB",
        )

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    ref_files = sorted(REF_DIR.glob("*")) if REF_DIR.exists() else []
    print(f"[ART-01] references/: {len(ref_files)} file(s)")
    if not ref_files:
        print("[ART-01] references/ empty — decoration proceeds as PROVISIONAL.")

    clear_scene()
    mats = build_materials()

    root = make_collection("DongSonDrum")
    c_body = make_collection("Body", root)
    c_head = make_collection("Head", root)
    c_decor = make_collection("Decor", root)
    c_prov = make_collection("Provisional", root)

    body = build_body(CONFIG, c_body, mats["bronze"])
    head = build_head(CONFIG, c_head, mats["bronze"])

    z_top = 0.012  # head dome height
    # Head decorative bands
    for i, (frac, width) in enumerate(CONFIG["head_bands"]):
        r = CONFIG["R_top"] * frac
        build_ring(f"Band_Head_{i:02d}_r{frac}", r, z_top + 0.0005,
                   width, 0.002, c_decor, mats["recess"])

    # Chevron relief rings
    for i, (frac, count, bump) in enumerate(CONFIG["chevron_rings"]):
        r = CONFIG["R_top"] * frac
        build_chevron_ring(
            f"PROVISIONAL_Chevron_Ring_{i:02d}",
            r, z_top + 0.0012, count, bump, c_prov, mats["bronze"])

    # Richer Dong Son motif rings (hạt gạo / đồng tiền / chim Lạc) —
    # schematic, provisional until references/ is populated.
    for i, (frac, kind, count, scale) in enumerate(CONFIG["head_motif_rings"]):
        r = CONFIG["R_top"] * frac
        z_m = z_top + 0.0015
        if kind == "dash":
            build_dash_ring(
                f"PROVISIONAL_Dash_Ring_{i:02d}_r{frac}",
                r, z_m, count, dash_len=scale, dash_width=scale * 0.35,
                height=0.0025, coll=c_prov, mat=mats["bronze"])
        elif kind == "coin":
            build_coin_ring(
                f"PROVISIONAL_Coin_Ring_{i:02d}_r{frac}",
                r, z_m, count, coin_r=scale, height=0.0025,
                coll=c_prov, mat=mats["bronze"])
        elif kind == "bird":
            build_bird_ring(
                f"PROVISIONAL_Bird_Ring_{i:02d}_r{frac}",
                r, z_m, count, bird_len=scale, height=0.003,
                coll=c_prov, mat=mats["bronze"])

    # Sun motif (centre)
    build_sun(CONFIG, z_top, c_prov, mats["bronze"])

    # Body decorative bands (two around the mantle, one at the foot)
    for i, (z_frac, width) in enumerate([(0.18, 0.004), (0.55, 0.004), (0.92, 0.006)]):
        z_pos = -CONFIG["height"] * z_frac
        # approximate radius at this z by sampling profile
        R_at = CONFIG["R_top"] * (0.95 if z_frac < 0.4 else 0.84 if z_frac < 0.7 else 0.98)
        build_ring(f"Band_Body_{i:02d}", R_at, z_pos, width, 0.0025,
                   c_decor, mats["recess"], segs=96)

    # Shoulder + foot bird friezes
    def _place_bird_frieze(name_suffix, fr):
        z_pos = -CONFIG["height"] * fr["z_frac"]
        r_pos = r_at_z_frac(CONFIG, fr["z_frac"])
        build_ring(f"Band_{name_suffix}_Top", r_pos,
                   z_pos + fr["bird_height"] * 0.65, 0.003, 0.002,
                   c_decor, mats["recess"])
        build_ring(f"Band_{name_suffix}_Bot", r_pos,
                   z_pos - fr["bird_height"] * 0.65, 0.003, 0.002,
                   c_decor, mats["recess"])
        build_bird_frieze_wall(
            f"PROVISIONAL_{name_suffix}_Bird_Frieze",
            r_pos, z_pos, fr["count"],
            fr["bird_len"], fr["bird_height"], fr["raise"],
            c_prov, mats["bronze"])

    _place_bird_frieze("Shoulder", CONFIG["shoulder_bird_frieze"])
    _place_bird_frieze("Foot",     CONFIG["foot_bird_frieze"])

    # Other body friezes
    for i, (kind, z_frac, count, scale, raise_h) in enumerate(CONFIG["body_friezes"]):
        z_pos = -CONFIG["height"] * z_frac
        r_pos = r_at_z_frac(CONFIG, z_frac)

        # Vertical half-extent of the frieze band — depends on motif kind.
        if kind == "sawtooth":
            half_h = scale * 0.6
        elif kind == "coin":
            half_h = scale * 1.2
        elif kind == "spiral":
            half_h = scale * 0.28
        elif kind == "boat":
            half_h = scale * 0.22
        elif kind == "longhouse":
            half_h = scale * 0.22
        else:
            half_h = 0.01

        # Frame lines above and below each frieze
        build_ring(f"Band_BodyFrieze_{i:02d}_Top", r_pos,
                   z_pos + half_h, 0.002, 0.0015, c_decor, mats["recess"])
        build_ring(f"Band_BodyFrieze_{i:02d}_Bot", r_pos,
                   z_pos - half_h, 0.002, 0.0015, c_decor, mats["recess"])

        if kind == "sawtooth":
            build_sawtooth_wall(
                f"PROVISIONAL_Body_Sawtooth_{i:02d}",
                r_pos, z_pos, count, scale, raise_h, c_prov, mats["bronze"])
        elif kind == "coin":
            build_coin_frieze_wall(
                f"PROVISIONAL_Body_Coin_{i:02d}",
                r_pos, z_pos, count, scale, raise_h, c_prov, mats["bronze"])
        elif kind == "spiral":
            build_spiral_wall(
                f"PROVISIONAL_Body_Spiral_{i:02d}",
                r_pos, z_pos, count, scale, raise_h, c_prov, mats["bronze"])
        elif kind == "boat":
            build_boat_wall(
                f"PROVISIONAL_Body_Boat_{i:02d}",
                r_pos, z_pos, count, scale, raise_h, c_prov, mats["bronze"])
        elif kind == "longhouse":
            build_longhouse_wall(
                f"PROVISIONAL_Body_Longhouse_{i:02d}",
                r_pos, z_pos, count, scale, raise_h, c_prov, mats["bronze"])

    # Patina accent: duplicate body shell with a patina material at slight offset
    # (shortcut: visual only, no procedural mask — upgrade to vertex-colour mask
    # once baking is in the pipeline)
    patina = body.copy()
    patina.data = body.data.copy()
    patina.name = "Drum_Body_Patina_Overlay"
    bpy.context.scene.collection.objects.link(patina)
    link(patina, c_decor)
    assign(patina, mats["patina"])
    # tiny outward offset so it doesn't z-fight
    sol = patina.modifiers.get("Solidify")
    if sol:
        sol.thickness = -CONFIG["wall"] * 0.9
    patina.scale = (1.004, 1.004, 1.001)

    # Provisional frogs at cardinal points on the rim
    R = CONFIG["R_top"]
    for i in range(CONFIG["frogs"]):
        a = 2 * math.pi * i / CONFIG["frogs"]
        loc = (R * 0.95 * math.cos(a), R * 0.95 * math.sin(a), 0.03)
        build_frog(f"PROVISIONAL_Frog_{i:02d}", loc,
                   CONFIG["frog_scale"], c_prov, mats["bronze"])

    c_stage = make_collection("Stage", root)
    build_ground_plane(CONFIG, c_stage)

    setup_camera_and_lights(CONFIG)

    # GUI-friendly defaults: fast viewport engine + hide heavy Provisional
    # layer in viewport (still rendered). Preview render scripts override the
    # engine back to Cycles explicitly, so this does not affect renders.
    for engine in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            bpy.context.scene.render.engine = engine
            break
        except TypeError:
            continue
    prov_lc = (bpy.context.view_layer.layer_collection
               .children.get("DongSonDrum", bpy.context.view_layer.layer_collection)
               .children.get("Provisional"))
    if prov_lc is not None:
        prov_lc.hide_viewport = True  # the 👁 eye in Outliner

    bpy.context.view_layer.update()

    inv, total_polys = inventory()
    export_all()

    # QC report
    print("\n" + "=" * 70)
    print("ART-01 DONG SON DRUM — QC REPORT")
    print("=" * 70)
    print(f"Objects: {len(bpy.data.objects)}")
    print(f"Total polygons (pre-modifier): {total_polys}")
    print(f"Materials: {[m.name for m in bpy.data.materials]}")
    for name, meta in inv.items():
        if meta["type"] == "MESH":
            print(f"  - {name:40s} dims={meta['dims_m']} polys={meta['polys']} "
                  f"mats={meta['materials']} mods={meta['modifiers']}")
        else:
            print(f"  - {name:40s} type={meta['type']}")

    ok_blend = BLEND_PATH.exists() and BLEND_PATH.stat().st_size > 0
    ok_glb   = GLB_PATH.exists() and GLB_PATH.stat().st_size > 0
    print(f".blend  -> {BLEND_PATH}  exists={ok_blend}  "
          f"size={BLEND_PATH.stat().st_size if ok_blend else 0} bytes")
    print(f".glb    -> {GLB_PATH}    exists={ok_glb}    "
          f"size={GLB_PATH.stat().st_size if ok_glb else 0} bytes")

    print("\nPROVISIONAL FEATURES (replace once references/ is populated):")
    print("  - Sun ray count (currently", CONFIG["sun_rays"], "— period examples vary)")
    print("  - Inter-ray darts (schematic, not scanned from a specific artefact)")
    print("  - Hạt gạo (dash) rings — schematic rice-grain tick pattern")
    print("  - Đồng tiền (coin) rings — schematic double-circle motif")
    print("  - Chim Lạc (bird) frieze — kite-and-wing silhouette, not a scan")
    print("  - Chevron bands — răng cưa motif placeholder")
    print("  - Frog figurines — blocky stand-ins")
    print("  - Overall silhouette tuned to Heger-I generic, not a specific artefact")

    if not (ok_blend and ok_glb):
        print("\n[ART-01] EXPORT FAILED")
        sys.exit(2)
    print("\n[ART-01] Build complete.")

if __name__ == "__main__":
    main()
