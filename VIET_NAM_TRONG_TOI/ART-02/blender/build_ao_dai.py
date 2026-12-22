"""Build ART-02 Vietnamese Ao Dai on a neutral female mannequin.

Run headless:
  /Applications/Blender.app/Contents/MacOS/Blender --background --python \
    blender/build_ao_dai.py

Writes:
  blender/ART-02_Ao_Dai.blend
  exports/vietnamese-ao-dai.glb

Approach: no cloth simulation. Garment is lofted from body cross-sections at
(body_radius + ease), with Solidify + SubSurf for thickness and smoothness,
and a small sinusoidal perturbation on the lower panels for drape.
shortcut: no cloth sim, upgrade to a baked sim once a rigged pose is needed
"""

import bpy
import bmesh
import math
import sys
from pathlib import Path
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
BLEND_PATH = ROOT / "blender" / "ART-02_Ao_Dai.blend"
GLB_PATH   = ROOT / "exports" / "vietnamese-ao-dai.glb"

# ---------------------------------------------------------------------------
# CONFIG  (all metres)
# ---------------------------------------------------------------------------
CONFIG = {
    # mannequin silhouette: (z_height, radius_x, radius_y), top -> bottom
    # Head trimmed — dress-form look, neck stops just inside the collar
    "torso_profile": [
        (1.52, 0.060, 0.060),  # neck stump (top of mannequin)
        (1.46, 0.170, 0.115),  # shoulder
        (1.36, 0.155, 0.110),  # upper chest
        (1.28, 0.160, 0.115),  # bust
        (1.18, 0.135, 0.090),  # under bust
        (1.10, 0.120, 0.085),  # waist
        (1.03, 0.140, 0.100),
        (0.98, 0.170, 0.115),  # hip
        (0.90, 0.170, 0.115),  # upper thigh (merged)
    ],
    # arm and sleeve share the SAME shoulder anchor so the sleeve always
    # contains the arm (no mannequin showing through under a colored silk)
    "shoulder_x":    0.070,
    "shoulder_z":    1.38,
    "wrist_x":       0.300,
    "wrist_z":       0.85,
    "arm_r_shoulder": 0.055,
    "arm_r_wrist":    0.035,
    "sleeve_shoulder_x": 0.070,
    "sleeve_shoulder_z": 1.38,
    # legs
    "leg_sep_x":    0.070,   # half-separation at hip
    "hip_z":        0.98,
    "ankle_x":      0.085,
    "ankle_z":      0.04,
    "leg_r_hip":    0.090,
    "leg_r_knee":   0.070,
    "leg_r_ankle":  0.045,

    # garment
    "ease":              0.014,   # outward offset from body
    "fabric_thickness":  0.0018,
    "subsurf_levels":    2,
    "collar_h":          0.040,
    "collar_ease":       0.010,
    "collar_keyhole":    0.08,     # rad of HALF opening at front-center (~9° total)
    "slit_z":            1.10,    # natural WAIST — where Ao Dai xẻ tà begins
    "slit_gap":          0.020,   # thin opening at each side below slit
    "hem_z":             0.18,    # bottom of garment panels (near ankle)
    "panel_flare":       0.055,   # extra radius added at hem (flare out)
    "drape_amp":         0.012,   # sinusoidal fold amplitude on lower panels (bigger = softer flow)
    "drape_freq_a":      5,       # folds around the circumference
    # button row ("nút áo chéo") from collar front to the right armpit
    "buttons_count":     6,
    "button_r":          0.010,
    "button_offset":     0.015,                  # outward offset from body, so buttons sit on top of silk
    "button_start":      (0.018, 0.128, 1.465),  # near front-right of collar
    "button_end":        (0.145, 0.085, 1.240),  # near right armpit seam
    "trouser_top_z":     1.09,    # just under waist (slit_z=1.10) — fitted at the waist
    "trouser_r_top":     0.075,   # Ao Dai quần: narrow at waist (fits inside bodice)
    "trouser_r_hem":     0.120,   # Ao Dai quần: wide bell-leg at the hem
    "trouser_hem_z":     0.02,
    "trouser_ease":      0.030,
    "trouser_hem_flare": 0.040,
    "sleeve_ease":       0.010,
    "sleeve_hem_flare":  0.012,

    # resolution
    "ring_segments":     48,
    "profile_steps":     80,
    "arm_steps":         24,
    "leg_steps":         28,
    "collar_steps":      6,
}


# ---------------------------------------------------------------------------
# scene / mesh helpers
# ---------------------------------------------------------------------------
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_collection(name, parent=None):
    coll = bpy.data.collections.new(name)
    (parent or bpy.context.scene.collection).children.link(coll)
    return coll


def link(obj, coll):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)


def assign(obj, mat):
    if obj.data is None or not hasattr(obj.data, "materials"):
        return
    obj.data.materials.clear()
    obj.data.materials.append(mat)


def smooth_shade(obj):
    for p in obj.data.polygons:
        p.use_smooth = True


def interp_profile(points, z):
    """Piecewise linear (rx, ry) at z. points sorted top -> bottom by z."""
    if z >= points[0][0]:
        return points[0][1], points[0][2]
    if z <= points[-1][0]:
        return points[-1][1], points[-1][2]
    for i in range(len(points) - 1):
        z1, rx1, ry1 = points[i]
        z2, rx2, ry2 = points[i + 1]
        if z2 <= z <= z1:
            t = (z1 - z) / (z1 - z2)
            return rx1 + t * (rx2 - rx1), ry1 + t * (ry2 - ry1)
    return points[-1][1], points[-1][2]


def build_loft(name, rings, collection, close_bottom=True, close_top=True):
    """Build a mesh by stitching a sequence of rings of equal length.
    Also assigns UVs: U around the ring, V down the length (vertical on torso)
    so anisotropic silk highlights run along the garment grain."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    vert_grid = []
    for ring in rings:
        row = [bm.verts.new(Vector(p)) for p in ring]
        vert_grid.append(row)
    bm.verts.ensure_lookup_table()
    rows_n = len(rings)
    segs = len(rings[0])
    for i in range(rows_n - 1):
        r0 = vert_grid[i]
        r1 = vert_grid[i + 1]
        v0 = i / (rows_n - 1)
        v1 = (i + 1) / (rows_n - 1)
        for j in range(segs):
            jn = (j + 1) % segs
            f = bm.faces.new((r0[j], r0[jn], r1[jn], r1[j]))
            u0 = j / segs
            u1 = (j + 1) / segs
            for loop, (uu, vv) in zip(
                    f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                loop[uv].uv = (uu, vv)
    if close_bottom:
        bm.faces.new(list(reversed(vert_grid[-1])))
    if close_top:
        bm.faces.new(list(vert_grid[0]))
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()
    if me.uv_layers:
        me.uv_layers[0].active = True
        me.uv_layers[0].active_render = True
    obj = bpy.data.objects.new(name, me)
    collection.objects.link(obj)
    smooth_shade(obj)
    return obj


def build_loft_open_strip(name, rings, collection):
    """Build an open strip (no closing seam around the ring, no end caps).
    UVs: U across the strip, V down the length."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    vert_grid = []
    for ring in rings:
        row = [bm.verts.new(Vector(p)) for p in ring]
        vert_grid.append(row)
    bm.verts.ensure_lookup_table()
    rows_n = len(rings)
    cols = len(rings[0])
    for i in range(rows_n - 1):
        r0 = vert_grid[i]
        r1 = vert_grid[i + 1]
        v0 = i / (rows_n - 1)
        v1 = (i + 1) / (rows_n - 1)
        for j in range(cols - 1):
            f = bm.faces.new((r0[j], r0[j + 1], r1[j + 1], r1[j]))
            u0 = j / (cols - 1)
            u1 = (j + 1) / (cols - 1)
            for loop, (uu, vv) in zip(
                    f.loops, [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]):
                loop[uv].uv = (uu, vv)
    me = bpy.data.meshes.new(name + "_Mesh")
    bm.to_mesh(me)
    bm.free()
    if me.uv_layers:
        me.uv_layers[0].active = True
        me.uv_layers[0].active_render = True
    obj = bpy.data.objects.new(name, me)
    collection.objects.link(obj)
    smooth_shade(obj)
    return obj


# ---------------------------------------------------------------------------
# mannequin (one joined object)
# ---------------------------------------------------------------------------
def build_torso_bmesh(cfg):
    bm = bmesh.new()
    pts = cfg["torso_profile"]
    segs = cfg["ring_segments"]
    rows = []
    n = cfg["profile_steps"]
    z_top, z_bot = pts[0][0], pts[-1][0]
    for i in range(n + 1):
        t = i / n
        z = z_top + t * (z_bot - z_top)
        rx, ry = interp_profile(pts, z)
        ring = []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            ring.append(bm.verts.new(Vector((rx * math.cos(a),
                                             ry * math.sin(a), z))))
        rows.append(ring)
    bm.verts.ensure_lookup_table()
    for i in range(len(rows) - 1):
        for j in range(segs):
            jn = (j + 1) % segs
            bm.faces.new((rows[i][j], rows[i][jn],
                          rows[i + 1][jn], rows[i + 1][j]))
    # cap top (flat head top) and bottom (flat hip bottom) with ngons
    bm.faces.new(list(rows[0]))
    bm.faces.new(list(reversed(rows[-1])))
    return bm


def _tube_along(bm, start, end, r0, r1, segs, steps,
                frame_up=Vector((0, 0, 1))):
    axis = (end - start)
    length = axis.length
    if length < 1e-6:
        return []
    axis = axis / length
    up = frame_up
    right = axis.cross(up)
    if right.length < 1e-4:
        up = Vector((0, 1, 0))
        right = axis.cross(up)
    right.normalize()
    up2 = right.cross(axis).normalized()
    rows = []
    for i in range(steps + 1):
        t = i / steps
        c = start + axis * (length * t)
        r = r0 + t * (r1 - r0)
        ring = []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            off = right * (r * math.cos(a)) + up2 * (r * math.sin(a))
            ring.append(bm.verts.new(c + off))
        rows.append(ring)
    bm.verts.ensure_lookup_table()
    for i in range(len(rows) - 1):
        for j in range(segs):
            jn = (j + 1) % segs
            bm.faces.new((rows[i][j], rows[i][jn],
                          rows[i + 1][jn], rows[i + 1][j]))
    # cap ends with ngons
    bm.faces.new(list(rows[0]))
    bm.faces.new(list(reversed(rows[-1])))
    return rows


def build_mannequin(cfg, collection):
    """Torso + two arms + two legs, joined into one object."""
    bm = build_torso_bmesh(cfg)
    segs = cfg["ring_segments"] // 2  # half-res for limbs
    # arms
    for sign in (-1, +1):
        start = Vector((sign * cfg["shoulder_x"], 0, cfg["shoulder_z"]))
        end   = Vector((sign * cfg["wrist_x"],    0, cfg["wrist_z"]))
        _tube_along(bm, start, end,
                    cfg["arm_r_shoulder"], cfg["arm_r_wrist"],
                    segs, cfg["arm_steps"])
    # legs
    for sign in (-1, +1):
        hip   = Vector((sign * cfg["leg_sep_x"], 0, cfg["hip_z"]))
        ankle = Vector((sign * cfg["ankle_x"],   0, cfg["ankle_z"]))
        _tube_along(bm, hip, ankle,
                    cfg["leg_r_hip"], cfg["leg_r_ankle"],
                    segs, cfg["leg_steps"])
    me = bpy.data.meshes.new("Mannequin_Mesh")
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new("Mannequin", me)
    collection.objects.link(obj)
    smooth_shade(obj)
    # a mild subsurf for silhouette
    m = obj.modifiers.new("MannequinSubsurf", "SUBSURF")
    m.levels = 1
    m.render_levels = 2
    return obj


# ---------------------------------------------------------------------------
# garment pieces
# ---------------------------------------------------------------------------
def _panel_profile(cfg):
    """Garment radial profile keyed by z, from collar down to hem.
    Reuses torso_profile where it overlaps, flares below hip."""
    pts = list(cfg["torso_profile"])
    # trim the head/crown off (garment starts at neck base ~1.48)
    pts = [(z, rx, ry) for (z, rx, ry) in pts if z <= 1.49]
    # extend below hip with gentle flare down to hem
    hip_z, hip_rx, hip_ry = pts[-1]
    hem_z = cfg["hem_z"]
    flare = cfg["panel_flare"]
    steps = 6
    for i in range(1, steps + 1):
        t = i / steps
        z = hip_z + t * (hem_z - hip_z)
        rx = hip_rx + t * flare
        ry = hip_ry + t * flare * 0.8
        pts.append((z, rx, ry))
    return pts


def _panel_ring(cfg, z, side, drape_phase=0.0):
    """One half-ring at height z for a garment panel.
    side = +1 → front (tà trước, covers +Y hemisphere)
    side = -1 → back  (tà sau,  covers -Y hemisphere)
    Seams land at the sides (x=±rx, y=0) — that's where the xẻ tà opens."""
    pts = _panel_profile(cfg)
    rx, ry = interp_profile(pts, z)
    rx += cfg["ease"]
    ry += cfg["ease"]
    segs = cfg["ring_segments"]
    # fold perturbation only on the free lower panel — amplitude grows
    # quadratically toward the hem so folds deepen like real draped silk
    drape = 0.0
    if z < cfg["slit_z"] - 0.02:
        drape_range = (cfg["slit_z"] - cfg["hem_z"])
        d = (cfg["slit_z"] - z) / max(drape_range, 1e-4)
        drape = cfg["drape_amp"] * d * d
    # Angle sweep: front panel from 0 (+X, right side) to π (-X, left side),
    # going through π/2 (+Y, front). Back panel the mirror half. Below slit_z
    # pull the edges in by slit_gap so a thin opening shows between panels.
    gap = cfg["slit_gap"] if z < cfg["slit_z"] else 0.0
    if side > 0:
        a0 = 0.0 + gap
        a1 = math.pi - gap
    else:
        a0 = math.pi + gap
        a1 = 2 * math.pi - gap
    ring = []
    for j in range(segs + 1):
        a = a0 + (a1 - a0) * (j / segs)
        # multi-frequency wobble + z-dependent phase twist = softer natural drape
        f = cfg["drape_freq_a"]
        wobble = drape * (
            math.sin(f * a + drape_phase + z * 3.0)
            + 0.35 * math.sin(f * 2.3 * a + drape_phase * 0.7)
        )
        x = (rx + wobble) * math.cos(a)
        y = (ry + wobble) * math.sin(a)
        ring.append((x, y, z))
    return ring


def build_garment_panel(cfg, side, name, collection):
    pts = _panel_profile(cfg)
    z_top = pts[0][0]
    z_bot = pts[-1][0]
    n = cfg["profile_steps"]
    rings = []
    phase = 0.0 if side > 0 else math.pi / cfg["drape_freq_a"]
    for i in range(n + 1):
        t = i / n
        z = z_top + t * (z_bot - z_top)
        rings.append(_panel_ring(cfg, z, side, phase))
    return build_loft_open_strip(name, rings, collection)


def build_collar(cfg, collection):
    """Stand-up collar with a small front-center keyhole opening (khuyết cổ)."""
    pts = cfg["torso_profile"]
    z_base = 1.47
    z_top  = z_base + cfg["collar_h"]
    segs = cfg["ring_segments"]
    n = cfg["collar_steps"]
    kh = cfg["collar_keyhole"]
    # Sweep goes CCW around the neck starting just past the keyhole on one
    # side (π/2 + kh) all the way around to the other side (π/2 - kh + 2π)
    a_start = math.pi / 2 + kh
    a_end   = math.pi / 2 - kh + 2 * math.pi
    rings = []
    for i in range(n + 1):
        t = i / n
        z = z_base + t * (z_top - z_base)
        rx, ry = interp_profile(pts, z)
        rx += cfg["collar_ease"]
        ry += cfg["collar_ease"]
        lean = 1.0 + 0.03 * t
        ring = []
        for j in range(segs + 1):
            a = a_start + (a_end - a_start) * (j / segs)
            ring.append((rx * lean * math.cos(a),
                         ry * lean * math.sin(a), z))
        rings.append(ring)
    return build_loft_open_strip("AoDai_Collar", rings, collection)


def build_sleeve(cfg, side, collection):
    """side: 'L' or 'R'."""
    sign = -1 if side == "L" else +1
    shoulder = Vector((sign * cfg["sleeve_shoulder_x"], 0,
                       cfg["sleeve_shoulder_z"]))
    wrist    = Vector((sign * cfg["wrist_x"], 0, cfg["wrist_z"]))
    axis = (wrist - shoulder).normalized()
    length = (wrist - shoulder).length
    up = Vector((0, 0, 1))
    right = axis.cross(up)
    if right.length < 1e-4:
        right = Vector((1, 0, 0))
    right.normalize()
    up2 = right.cross(axis).normalized()
    segs = cfg["ring_segments"]
    steps = cfg["arm_steps"]
    # no inflated shoulder cap — the first ring sits inside the bodice and
    # the sleeve emerges through the shoulder surface instead of over it
    r0 = cfg["arm_r_shoulder"] + cfg["sleeve_ease"]
    r1 = cfg["arm_r_wrist"]    + cfg["sleeve_ease"]
    rings = []
    for i in range(steps + 1):
        t = i / steps
        center = shoulder + axis * (length * t)
        r = r0 + t * (r1 - r0)
        if t > 0.9:
            r += cfg["sleeve_hem_flare"] * (t - 0.9) * 10
        ring = []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            off = right * (r * math.cos(a)) + up2 * (r * math.sin(a))
            ring.append(tuple(center + off))
        rings.append(ring)
    name = f"AoDai_Sleeve_{side}"
    # close_bottom closes the wrist cuff (visible); top is hidden in bodice
    return build_loft(name, rings, collection,
                      close_bottom=True, close_top=False)


def build_trouser(cfg, side, collection):
    sign = -1 if side == "L" else +1
    hip   = Vector((sign * cfg["leg_sep_x"], 0, cfg["trouser_top_z"]))
    ankle = Vector((sign * (cfg["ankle_x"] + 0.02),
                    0, cfg["trouser_hem_z"]))
    axis = (ankle - hip).normalized()
    length = (ankle - hip).length
    right = axis.cross(Vector((0, 0, 1)))
    if right.length < 1e-4:
        right = Vector((1, 0, 0))
    right.normalize()
    up2 = right.cross(axis).normalized()
    segs = cfg["ring_segments"]
    steps = cfg["leg_steps"]
    # Ao Dai quần shape: fitted at the waist, wide bell-leg at the hem.
    r0 = cfg["trouser_r_top"]
    r1 = cfg["trouser_r_hem"]
    rings = []
    for i in range(steps + 1):
        t = i / steps
        center = hip + axis * (length * t)
        r = r0 + t * (r1 - r0)
        ring = []
        for j in range(segs):
            a = 2 * math.pi * j / segs
            off = right * (r * math.cos(a)) + up2 * (r * math.sin(a))
            ring.append(tuple(center + off))
        rings.append(ring)
    name = f"Trouser_{side}"
    # close_bottom closes the ankle cuff (visible); top hidden under garment
    return build_loft(name, rings, collection,
                      close_bottom=True, close_top=False)


def build_buttons(cfg, mat, collection):
    """Row of small nút áo running from the front-right of the collar diagonally
    down to the right armpit — the traditional Ao Dai closure line."""
    start = Vector(cfg["button_start"])
    end   = Vector(cfg["button_end"])
    n = cfg["buttons_count"]
    r = cfg["button_r"]
    offset = cfg["button_offset"]
    for i in range(n):
        t = i / (n - 1) if n > 1 else 0
        pos = start.lerp(end, t)
        # push along the body-radial direction (XY plane) so the button
        # sits on the silk surface instead of inside it
        radial = Vector((pos.x, pos.y, 0))
        if radial.length > 1e-4:
            radial.normalize()
            pos = pos + radial * offset
        bpy.ops.mesh.primitive_uv_sphere_add(
            radius=r, segments=16, ring_count=10, location=tuple(pos))
        obj = bpy.context.active_object
        obj.name = f"Nut_Ao_{i:02d}"
        link(obj, collection)
        assign(obj, mat)
        smooth_shade(obj)


def add_garment_mods(obj, cfg):
    sol = obj.modifiers.new("Solidify", "SOLIDIFY")
    sol.thickness = cfg["fabric_thickness"]
    sol.offset = 1.0           # outward
    sol.use_rim = True
    ss = obj.modifiers.new("SubSurf", "SUBSURF")
    ss.levels = cfg["subsurf_levels"]
    ss.render_levels = cfg["subsurf_levels"]


# ---------------------------------------------------------------------------
# materials
# ---------------------------------------------------------------------------
def _new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m


def _principled(mat):
    return mat.node_tree.nodes.get("Principled BSDF")


def _set_input(bsdf, name_options, value):
    for name in name_options:
        if name in bsdf.inputs:
            bsdf.inputs[name].default_value = value
            return
    # harmless if neither name exists on this Blender version


def _silk_look(mat, base=(0.96, 0.95, 0.90, 1.0), rough=0.35, sheen=0.6,
               anisotropy=0.0, aniso_rotation=0.25,
               pattern_color=None, pattern_scale=55.0, pattern_amount=0.0):
    nt = mat.node_tree
    bsdf = _principled(mat)
    bsdf.inputs["Base Color"].default_value = base
    bsdf.inputs["Roughness"].default_value = rough
    # hoa văn — gold/metallic dot motif scattered across the silk
    if pattern_amount > 0 and pattern_color is not None:
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.feature = "F1"
        vor.inputs["Scale"].default_value = pattern_scale
        vor.location = (-900, 300)
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = (1, 1, 1, 1)
        ramp.color_ramp.elements[1].position = max(0.02, pattern_amount * 0.2)
        ramp.color_ramp.elements[1].color = (0, 0, 0, 1)
        ramp.location = (-680, 300)
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.inputs["Color1"].default_value = base            # background silk
        mix.inputs["Color2"].default_value = pattern_color   # motif dots
        mix.location = (-460, 300)
        nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
        nt.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
    # Sheen exists on Blender 4+/5 Principled
    if "Sheen Weight" in bsdf.inputs:
        bsdf.inputs["Sheen Weight"].default_value = sheen
        bsdf.inputs["Sheen Roughness"].default_value = 0.3
        bsdf.inputs["Sheen Tint"].default_value = (1.0, 0.98, 0.95, 1.0)
    # anisotropic silk: specular lobe stretches along the UV V axis, which the
    # loft routines align vertically down the garment. Need an explicit Tangent
    # node wired to the BSDF, otherwise the anisotropy value has no direction.
    if anisotropy > 0:
        _set_input(bsdf, ("Anisotropic", "Anisotropy"), anisotropy)
        _set_input(bsdf, ("Anisotropic Rotation",), aniso_rotation)
        tangent = nt.nodes.new("ShaderNodeTangent")
        tangent.direction_type = "UV_MAP"
        tangent.uv_map = "UVMap"
        tangent.location = (-500, -300)
        nt.links.new(tangent.outputs["Tangent"], bsdf.inputs["Tangent"])
    # subtle weave: noise -> bump
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 420
    noise.inputs["Detail"].default_value = 2
    noise.location = (-500, -100)
    bump = nt.nodes.new("ShaderNodeBump")
    # very gentle weave bump — anything louder scrambles the silk specular
    bump.inputs["Strength"].default_value = 0.015
    bump.location = (-220, -100)
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    # soft roughness variation
    rough_noise = nt.nodes.new("ShaderNodeTexNoise")
    rough_noise.inputs["Scale"].default_value = 18
    rough_noise.inputs["Detail"].default_value = 2
    rough_noise.location = (-500, 150)
    mix = nt.nodes.new("ShaderNodeMapRange")
    mix.inputs["To Min"].default_value = max(rough - 0.07, 0.05)
    mix.inputs["To Max"].default_value = rough + 0.07
    mix.location = (-220, 150)
    nt.links.new(rough_noise.outputs["Fac"], mix.inputs["Value"])
    nt.links.new(mix.outputs["Result"], bsdf.inputs["Roughness"])


def make_materials():
    mats = {}
    # traditional crimson Ao Dai silk (Tết / wedding palette) — sheen kept
    # low so the red doesn't wash out to pink from white backscatter
    silk = _new_mat("M_AoDai_Silk")
    _silk_look(silk, base=(0.72, 0.03, 0.05, 1.0), rough=0.22, sheen=0.1,
               anisotropy=0.85,
               pattern_color=(0.95, 0.78, 0.35, 1.0),   # hoa văn vàng
               pattern_scale=55.0, pattern_amount=1.0)
    mats["silk"] = silk

    seams = _new_mat("M_AoDai_Seams")
    _silk_look(seams, base=(0.78, 0.74, 0.65, 1.0), rough=0.45, sheen=0.3)
    mats["seams"] = seams

    inner = _new_mat("M_AoDai_InnerFabric")
    _silk_look(inner, base=(0.88, 0.85, 0.78, 1.0), rough=0.55, sheen=0.2)
    mats["inner"] = inner

    # classic contrast: warm ivory trousers under a crimson áo
    trs = _new_mat("M_Trousers_Silk")
    _silk_look(trs, base=(0.75, 0.70, 0.60, 1.0), rough=0.18, sheen=0.6,
               anisotropy=0.85)
    mats["trousers"] = trs

    # mannequin neutral matte
    mann = _new_mat("M_Mannequin")
    b = _principled(mann)
    b.inputs["Base Color"].default_value = (0.78, 0.74, 0.68, 1.0)
    b.inputs["Roughness"].default_value = 0.85
    mats["mannequin"] = mann

    # gold buttons (nút áo)
    gold = _new_mat("M_Buttons_Gold")
    b = _principled(gold)
    b.inputs["Base Color"].default_value = (0.95, 0.78, 0.35, 1.0)
    b.inputs["Metallic"].default_value = 0.95
    b.inputs["Roughness"].default_value = 0.25
    mats["gold"] = gold
    return mats


# ---------------------------------------------------------------------------
# lighting / cameras / world
# ---------------------------------------------------------------------------
def setup_world():
    scn = bpy.context.scene
    world = scn.world or bpy.data.worlds.new("World")
    scn.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = (0.015, 0.015, 0.018, 1.0)
    bg.inputs["Strength"].default_value = 0.6


def add_area_light(name, loc, target, size, energy, color, coll):
    data = bpy.data.lights.new(name, "AREA")
    data.size = size
    data.energy = energy
    data.color = color
    obj = bpy.data.objects.new(name, data)
    obj.location = loc
    direction = Vector(target) - Vector(loc)
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    coll.objects.link(obj)
    return obj


def setup_lighting(coll):
    # key (warm), fill (cool soft), rim (cool, back)
    # dimmer overall so lit areas sit mid-gray and the anisotropic specular
    # streak has display headroom to register above it (previous watts blew
    # everything to display-white under AgX)
    add_area_light("Light_Key",  (1.2, -1.4, 1.8), (0, 0, 1.0),
                   0.7, 250, (1.00, 0.94, 0.86), coll)
    add_area_light("Light_Fill", (-1.8, -0.9, 1.4), (0, 0, 1.0),
                   2.0, 25,  (0.84, 0.90, 1.00), coll)
    add_area_light("Light_Rim",  (-0.9, 1.9, 1.9), (0, 0, 1.1),
                   1.2, 120, (0.90, 0.96, 1.00), coll)


def add_camera(name, loc, target, lens, coll, active=False):
    data = bpy.data.cameras.new(name)
    data.lens = lens
    obj = bpy.data.objects.new(name, data)
    obj.location = loc
    direction = Vector(target) - Vector(loc)
    obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    coll.objects.link(obj)
    if active:
        bpy.context.scene.camera = obj
    return obj


def setup_cameras(coll):
    add_camera("Camera_ThreeQuarter", (2.1, -3.4, 1.55),
               (0.0, 0.0, 0.75), 55, coll, active=True)
    add_camera("Camera_Front", (0.0, -4.0, 1.05),
               (0.0, 0.0, 0.75), 55, coll)
    add_camera("Camera_Side",  (4.0,  0.0, 1.05),
               (0.0, 0.0, 0.75), 55, coll)


# ---------------------------------------------------------------------------
# QC / export
# ---------------------------------------------------------------------------
def inventory():
    inv = {}
    total = 0
    for o in bpy.data.objects:
        if o.type == "MESH":
            polys = len(o.data.polygons)
            total += polys
            inv[o.name] = {
                "type": "MESH",
                "polys": polys,
                "materials": [m.name for m in o.data.materials if m],
                "modifiers": [m.type for m in o.modifiers],
                "dims_m": tuple(round(d, 3) for d in o.dimensions),
            }
        else:
            inv[o.name] = {"type": o.type}
    return inv, total


def export_all():
    BLEND_PATH.parent.mkdir(parents=True, exist_ok=True)
    GLB_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    bpy.ops.export_scene.gltf(
        filepath=str(GLB_PATH),
        export_format="GLB",
        export_apply=True,
        export_yup=True,
    )


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------
def main():
    reset_scene()
    setup_world()
    root = make_collection("AoDai")
    c_mann  = make_collection("Mannequin", root)
    c_garm  = make_collection("Garment", root)
    c_trs   = make_collection("Trousers", root)
    c_light = make_collection("Lighting", root)
    c_cam   = make_collection("Cameras", root)

    mats = make_materials()

    # mannequin
    mann = build_mannequin(CONFIG, c_mann)
    assign(mann, mats["mannequin"])

    # garment pieces
    pieces = []
    front = build_garment_panel(CONFIG, +1, "AoDai_Front", c_garm)
    back  = build_garment_panel(CONFIG, -1, "AoDai_Back",  c_garm)
    collar = build_collar(CONFIG, c_garm)
    sl = build_sleeve(CONFIG, "L", c_garm)
    sr = build_sleeve(CONFIG, "R", c_garm)
    for p in (front, back, collar, sl, sr):
        assign(p, mats["silk"])
        add_garment_mods(p, CONFIG)
        pieces.append(p)

    # trousers
    tl = build_trouser(CONFIG, "L", c_trs)
    tr = build_trouser(CONFIG, "R", c_trs)
    for p in (tl, tr):
        assign(p, mats["trousers"])
        add_garment_mods(p, CONFIG)
        pieces.append(p)

    # nút áo chéo — gold button row on the front closure
    build_buttons(CONFIG, mats["gold"], c_garm)

    setup_lighting(c_light)
    setup_cameras(c_cam)

    # friendly viewport engine
    try:
        bpy.context.scene.render.engine = "BLENDER_EEVEE_NEXT"
    except TypeError:
        bpy.context.scene.render.engine = "BLENDER_EEVEE"

    bpy.context.view_layer.update()

    inv, total = inventory()
    export_all()

    print("\n" + "=" * 70)
    print("ART-02 VIETNAMESE AO DAI — QC REPORT")
    print("=" * 70)
    print(f"Objects: {len(bpy.data.objects)}")
    print(f"Total polygons (pre-modifier): {total}")
    print(f"Materials: {[m.name for m in bpy.data.materials]}")
    for name, meta in inv.items():
        if meta["type"] == "MESH":
            print(f"  - {name:28s} dims={meta['dims_m']} polys={meta['polys']} "
                  f"mats={meta['materials']} mods={meta['modifiers']}")
        else:
            print(f"  - {name:28s} type={meta['type']}")

    ok_blend = BLEND_PATH.exists() and BLEND_PATH.stat().st_size > 0
    ok_glb   = GLB_PATH.exists()   and GLB_PATH.stat().st_size   > 0
    print(f".blend  -> {BLEND_PATH}  exists={ok_blend}  "
          f"size={BLEND_PATH.stat().st_size if ok_blend else 0} bytes")
    print(f".glb    -> {GLB_PATH}    exists={ok_glb}    "
          f"size={GLB_PATH.stat().st_size if ok_glb else 0} bytes")
    print("\nLIMITATIONS:")
    print("  - Garment uses lofted geometry, not a cloth-sim bake.")
    print("  - Collar is a stand-up band without the front keyhole opening.")
    print("  - Mannequin is a neutral blob (torso + tube limbs, no face).")
    print("  - No printed motifs or embroidery; silk is a plain ivory weave.")
    if not (ok_blend and ok_glb):
        print("\n[ART-02] EXPORT FAILED")
        sys.exit(2)
    print("\n[ART-02] Build complete.")


if __name__ == "__main__":
    main()
