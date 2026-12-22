"""ART-05 B: nón ngựa Phú Gia (mê sườn đan mịn, lá lợp ngoài, thêu trong lòng, chụp bạc, quai vải đen).
Tham chiếu: references/ngua (vtc_29, tt4, tt2, bvh2). Kích thước ước lượng từ ảnh; số vành theo ảnh mặt trong.
Chữ Hán 壽/福 chỉ ở chụp bạc; không dựng chữ thêu đỏ (ảnh không đọc được). Hình thêu vẽ lại, không chép ảnh.
Chạy:  blender -b --factory-startup --python blender/build_non_ngua_phu_gia.py [-- --no-render]
"""
import math, os, sys
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from common import *

HAT = Hat(R=0.22, H=0.196, bulge=0.003)
LIFT = 0.20
S_QUAI = 0.64
CAP_S = 0.355          # mép chụp bạc (đường kính ~0,39 đường kính nón)

# màu chỉ
GOLD, GREEN, RED, PURPLE = (0.93, 0.66, 0.08), (0.07, 0.47, 0.22), (0.80, 0.08, 0.12), (0.42, 0.14, 0.58)
BLUE, PINK, WHITE = (0.10, 0.28, 0.66), (0.93, 0.30, 0.55), (0.95, 0.93, 0.85)


# ---------------------------------------------------------------- hình thêu
def cloud(c, x, y, r, col, turn=1):
    pts = [(x + r * (1 - t / 14) * math.cos(turn * t * 0.6), y + r * (1 - t / 14) * math.sin(turn * t * 0.6))
           for t in range(12)]
    c.line(pts, r * 0.42, col)


def dragon(c):
    body = [(x, 0.30 * math.sin(x * 5.2 + 0.6) * (0.7 + 0.3 * x)) for x in np.linspace(-0.82, 0.45, 40)]
    for i, (x, y) in enumerate(body[::2]):                                   # vây lưng
        c.poly([(x - .05, y + .08), (x + .01, y + .27), (x + .07, y + .08)], RED if i % 2 else GREEN)
    c.line(body, 0.07, GOLD, taper=3.2)
    c.line(body, 0.035, (0.98, 0.45, 0.05), taper=2.6)
    for x, y in body[6::3]:
        c.ellipse(x, y - 0.03, 0.028, 0.022, GREEN)
    for x, side in ((-0.35, -1), (0.12, -1)):                                 # chân
        y = 0.30 * math.sin(x * 5.2 + 0.6) * (0.7 + 0.3 * x)
        for a in (-0.5, 0, 0.5):
            c.line([(x, y), (x + .06, y + side * .2), (x + .06 + .1 * a, y + side * .34)], 0.035, GOLD)
    hx, hy = 0.58, body[-1][1] + 0.05
    c.ellipse(hx, hy, 0.17, 0.14, GOLD)
    c.poly([(hx + .08, hy + .06), (hx + .34, hy + .02), (hx + .12, hy - .02)], GOLD)
    c.poly([(hx + .08, hy - .05), (hx + .31, hy - .15), (hx + .04, hy - .12)], RED)
    c.ellipse(hx + .04, hy + .05, 0.045, 0.045, WHITE); c.ellipse(hx + .055, hy + .05, 0.022, 0.022, BLUE)
    for dy in (.20, .12):
        c.line([(hx - .02, hy + .1), (hx - .14, hy + dy + .1), (hx - .30, hy + dy + .08)], 0.035, GREEN)
    c.line([(hx + .3, hy + .03), (hx + .38, hy + .18), (hx + .30, hy + .30)], 0.022, RED)
    cloud(c, -0.78, -0.33, 0.17, PURPLE); cloud(c, -0.45, 0.50, 0.15, BLUE, -1)
    cloud(c, 0.30, -0.52, 0.17, BLUE); cloud(c, 0.78, -0.30, 0.14, PURPLE, -1)
    cloud(c, -0.05, 0.55, 0.12, PURPLE); cloud(c, 0.83, 0.48, 0.11, GREEN)


def phoenix(c):
    for k, col in enumerate((GREEN, BLUE, GOLD, PURPLE, RED)):                # đuôi
        a = -0.45 + 0.22 * k
        tail = [(-0.05 - 0.85 * t, -0.08 + a * t + 0.22 * math.sin(t * 4.2 + k * 0.5) * t) for t in np.linspace(0, 1, 18)]
        c.line(tail, 0.055, col, taper=0.6)
        c.ellipse(*tail[-1], 0.07, 0.055, col); c.ellipse(*tail[-1], 0.03, 0.025, WHITE)
    for k, col in enumerate((PURPLE, BLUE, GREEN, GOLD, RED)):                 # cánh
        c.poly([(0.0, 0.0), (-0.52 + 0.16 * k, 0.74 - 0.03 * k), (-0.30 + 0.17 * k, 0.60 - 0.05 * k), (0.2, 0.05)], col)
    c.ellipse(0.10, -0.04, 0.27, 0.17, GOLD, 0.4)
    c.ellipse(0.12, -0.07, 0.15, 0.09, RED, 0.4)
    c.line([(0.28, 0.05), (0.45, 0.22), (0.50, 0.40), (0.60, 0.48)], 0.11, GOLD, taper=0.7)
    c.ellipse(0.64, 0.48, 0.11, 0.085, GOLD)
    c.poly([(0.72, 0.52), (0.92, 0.44), (0.72, 0.43)], RED)
    c.ellipse(0.66, 0.50, 0.025, 0.025, BLUE)
    for d in (0.0, 0.12, 0.24):
        c.line([(0.60, 0.55), (0.52 - d, 0.72), (0.40 - d, 0.76 - d * .4)], 0.028, PINK)
    cloud(c, 0.55, -0.45, 0.17, BLUE); cloud(c, 0.80, 0.02, 0.13, PURPLE, -1); cloud(c, 0.15, -0.55, 0.13, PURPLE)


def fruit(c):
    for a in (-2.6, -1.9, -1.1, -0.4, 0.55, 2.6):
        c.ellipse(0.55 * math.cos(a), 0.55 * math.sin(a) - 0.05, 0.28, 0.13, GREEN, a)
    c.ellipse(-0.2, 0.05, 0.33, 0.38, PINK, 0.4); c.ellipse(0.2, 0.05, 0.33, 0.38, PINK, -0.4)
    c.poly([(-.2, .32), (0, .68), (.2, .32)], PINK)
    c.ellipse(0, -0.02, 0.17, 0.22, GOLD)
    cloud(c, -0.55, 0.45, 0.2, PURPLE); cloud(c, 0.55, 0.45, 0.2, BLUE, -1)


def flower(c, a, b):
    for x, y in ((0, .45), (.45, 0), (0, -.45), (-.45, 0)):
        c.poly([(x - .32, y), (x, y + .32), (x + .32, y), (x, y - .32)], a)
        c.ellipse(x, y, .10, .10, b)
    c.ellipse(0, 0, .14, .14, b)


def stitched(name, draw, cells):
    """raster theo ô mũi thêu: lỗ nhỏ giữa các mũi, sắc độ chỉ lệch nhẹ"""
    c = Canvas(cells * 2, cells * 2); draw(c)
    a = np.repeat(np.repeat(c.a[::2, ::2], 6, 0), 6, 1)
    i, j = np.mgrid[0:cells * 6, 0:cells * 6] % 6
    thread = 1.0 - 0.22 * ((i == 0) | (j == 0)) + 0.10 * ((i == j) | (i + j == 5))
    shade = np.repeat(np.repeat(RNG.uniform(0.9, 1.08, (cells, cells)), 6, 0), 6, 1)
    a[..., :3] *= (thread * shade)[..., None]
    img = image(name, a, fmt="PNG")
    bump = np.where(a[..., 3] > 0, np.sin((i + j + 1) * math.pi / 6) ** 2, 0.0)
    return img, normal_from_height(name + "_normal", bump, 1.4)


def patch(name, th, s, w, h, mat, col, off=-0.0021):
    """miếng thêu bám mặt trong, rộng w (cung), cao h (dọc biên dạng); đầu hình quay về đỉnh"""
    n, m = 10, 14
    ss = [s - (h / 2) / HAT.slant + (h / HAT.slant) * i / n for i in range(n + 1)]
    P = [[HAT.pt(si, th + (j / m - 0.5) * w / (HAT.R * si), off) for j in range(m + 1)] for si in ss]
    # nhìn từ trong ra: đảo u để hình không bị lật gương
    return grid(name, P, lambda i, j: (j / m, 1 - i / n), mat, col, flip=True)


# ---------------------------------------------------------------- texture thân
def leaf_maps():
    h, w = 1024, 2048
    fib = vnoise(h, w, 4, 1024) - 0.5
    fib2 = vnoise(h, w, 8, 360) - 0.5
    fine = vnoise(h, w, 300, 2048) - 0.5
    blotch = vnoise(h, w, 7, 18) - 0.5
    k = 1 + 0.17 * fib + 0.11 * fib2 + 0.04 * fine + 0.08 * blotch
    s = np.linspace(0, 1, h)[:, None]
    k = k * (1 - 0.05 * np.exp(-((s - 0.72) / 0.004) ** 2))        # vết vành hằn qua lá
    return np.array((0.93, 0.80, 0.52)) * k[..., None], fib * 1.0 + fib2 * 0.6


def lattice_maps():
    """mê sườn: nan dọc + vòng sợi + nan xiên"""
    h, w = 1024, 2048
    u = np.linspace(0, 1, w, endpoint=False)[None, :]
    v = np.linspace(0, 1, h, endpoint=False)[:, None]

    def lines(t, width):
        d = np.abs((t % 1) - 0.5) * 2
        return np.clip((d - (1 - width)) / width, 0, 1)
    jit = (vnoise(h, w, 64, 128) - 0.5) * 0.25
    warp = lines(u * 420 + jit, 0.55)
    weft = lines(v * 150 + jit, 0.45)
    diag = np.maximum(lines(u * 56 + v * 9, 0.10), lines(u * 56 - v * 9, 0.10))
    hgt = np.maximum(np.maximum(warp * 0.8, weft), diag * 1.2)
    k = 0.80 + 0.22 * hgt + 0.12 * (vnoise(h, w, 8, 20) - 0.5) + 0.08 * (vnoise(h, w, 500, 1024) - 0.5)
    return np.array((0.86, 0.74, 0.50)) * k[..., None], hgt


def crown_maps():
    """các vòng chỉ màu quanh đỉnh (mặt trong), u quanh nón, v: 0 = tâm"""
    h, w = 512, 2048
    u = np.linspace(0, 1, w, endpoint=False)[None, :] * np.ones((h, 1))
    v = np.clip(np.linspace(0, 1, h) / 0.235, 0, 1)[:, None] * np.ones((1, w))   # shell dùng v = s
    a = np.zeros((h, w, 4), np.float32)

    def band(v0, v1, col, mask=True):
        a[(v >= v0) & (v < v1) & mask] = (*col, 1)
    band(0.18, 0.24, WHITE); band(0.20, 0.22, RED, (u * 60 % 1) < 0.5)
    band(0.30, 0.33, GREEN); band(0.36, 0.38, RED)
    band(0.40, 0.47, WHITE); band(0.42, 0.45, BLUE, (u * 40 % 1) < 0.45); band(0.42, 0.45, RED, (u * 40 % 1) > 0.6)
    band(0.50, 0.53, GREEN); band(0.55, 0.57, RED, (u * 160 % 1) < 0.6)
    fret = (v >= 0.86) & (v < 0.95)                      # hồi văn
    cell, y = u * 70 % 1, (v - 0.86) / 0.09
    key = ((y < 0.18) | (y > 0.82) | (cell < 0.14) | ((cell > 0.4) & (cell < 0.55) & (y < 0.7))
           | ((y > 0.55) & (y < 0.72) & (cell > 0.4) & (cell < 0.85)))
    a[fret & key] = (*RED, 1)
    band(0.97, 0.995, GREEN, (u * 200 % 1) < 0.7)
    return a


# ---------------------------------------------------------------- chụp bạc
def cap_relief(h=256, w=1024):
    """độ nổi theo (u quanh, t: 0 đỉnh chụp -> 1 mép): viền, rồng phụng, khung tròn chữ"""
    u = np.linspace(0, 1, w, endpoint=False)[None, :] * np.ones((h, 1))
    t = np.linspace(0, 1, h)[:, None] * np.ones((1, w))
    out = np.zeros((h, w))
    for t0, amp, wid in ((0.40, 1.0, .018), (0.80, 1.0, .018), (0.86, 0.8, .012), (0.95, 0.6, .012)):
        out = np.maximum(out, amp * np.exp(-((t - t0) / wid) ** 2))
    out = np.maximum(out, 0.45 * ((t > 0.815) & (t < 0.845)) * (np.sin(u * TAU * 90) > 0))
    out = np.maximum(out, 0.35 * ((np.sin(u * TAU * 220) * np.sin(t * 160) > 0.3) & (t > 0.42) & (t < 0.78)))
    stamps = [Canvas(256, 256), Canvas(256, 256)]
    dragon(stamps[0]); phoenix(stamps[1])
    flat = [s.a[..., 3] * (0.75 + 0.25 * s.a[..., :3].mean(2)) for s in stamps]
    for k in range(4):                                       # linh vật xen giữa 4 khung chữ
        du = (u - (k + 0.5) / 4 + 0.5) % 1 - 0.5
        x, y = du / 0.088, (0.61 - t) / 0.17
        m = (np.abs(x) < 1) & (np.abs(y) < 1)
        out[m] = np.maximum(out[m], flat[k % 2][((y[m] + 1) / 2 * 255).astype(int), ((x[m] + 1) / 2 * 255).astype(int)])
        du = (u - k / 4 + 0.5) % 1 - 0.5
        d = np.hypot(du / 0.034, (t - 0.61) / 0.155)
        out = np.where(d < 1.0, 0.1, out)
        out = np.maximum(out, np.exp(-((d - 1.0) / 0.09) ** 2))
    small = (t > 0.14) & (t < 0.36)                          # hoa trên tầng trong
    petals = np.cos(np.arctan2(t - 0.25, (u * 10 % 1 - 0.5) * 0.35) * 5)
    rad = np.hypot((u * 10 % 1 - 0.5) * 2.6, (t - 0.25) / 0.09)
    out[small & (rad < 0.7 + 0.3 * petals)] = 0.8
    soft = out.copy()
    for _ in range(3):
        soft = (soft + np.roll(soft, 1, 0) + np.roll(soft, -1, 0) + np.roll(soft, 1, 1) + np.roll(soft, -1, 1)) / 5
    return soft


def cap_s(t, th):
    """t 0..1 -> s trên nón; mép răng sò 24 múi"""
    edge = CAP_S * (1 - 0.055 * (1 - abs(math.sin(th * 12))) ** 1.5)
    return 0.035 + (edge - 0.035) * t


def cap_off(t, rel):
    return 0.0036 + 0.0032 * (t < 0.40) * min((0.40 - t) / 0.04, 1) + 0.0022 * rel


def chup(col):
    rel = cap_relief()
    hi, wi = rel.shape
    shade = 0.30 + 0.70 * np.clip(rel * 1.3, 0, 1) + 0.25 * (vnoise(hi, wi, 8, 40) - 0.5)
    bac = material("Ngua_Chup_Bac", rough=0.36, metal=1.0,
                   tex=image("ngua_chup_color", np.array((0.78, 0.76, 0.70)) * np.clip(0.55 + 0.5 * shade, 0, 1)[..., None]),
                   normal=normal_from_height("ngua_chup_normal", rel, 3.0))
    nt, ns = 240, 56
    P = []
    for i in range(ns + 1):
        t = i / ns
        row = []
        for j in range(nt + 1):
            th = TAU * j / nt
            r = rel[min(int(t * (hi - 1)), hi - 1), int(j / nt * wi) % wi]
            row.append(HAT.pt(cap_s(t, th), th, cap_off(t, r)))
        P.append(row)
    grid("ChupBac", P, lambda i, j: (j / nt, i / ns), bac, col)
    tube("ChupBac_Mep", [HAT.pt(cap_s(1, TAU * k / 384), TAU * k / 384, 0.0038) for k in range(384)],
         0.0011, bac, col, 6, closed=True)
    # chữ Hán trong 4 khung tròn (font CJK có sẵn của Blender)
    dg = bpy.context.evaluated_depsgraph_get()
    for k, ch in enumerate("壽福壽福"):
        cur = bpy.data.curves.new("chu", "FONT")
        cur.body, cur.size = ch, 1.0
        cur.align_x, cur.align_y = "CENTER", "CENTER"
        cur.offset = 0.012
        tmp = bpy.data.objects.new("chu", cur); col.objects.link(tmp)
        dg.update()
        me = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
        bpy.data.objects.remove(tmp); bpy.data.curves.remove(cur)
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.triangulate(bm, faces=bm.faces)
        for _ in range(2):
            bmesh.ops.subdivide_edges(bm, edges=[e for e in bm.edges if e.calc_length() > 0.12], cuts=1)
            bmesh.ops.triangulate(bm, faces=bm.faces)
        t_mid, span = 0.61, 0.21
        s_mid = 0.035 + (CAP_S - 0.035) * t_mid
        size = span * (CAP_S - 0.035) * HAT.slant           # chiều cao chữ (m)
        for v in bm.verts:
            x, y = v.co.x, v.co.y
            s = s_mid - y * size / HAT.slant
            th = TAU * k / 4 + x * size / (HAT.R * s)
            v.co = HAT.pt(s, th, cap_off(t_mid, 0.1) + 0.0009)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        out_dir = HAT.pt(s_mid, TAU * k / 4, 0.01) - HAT.pt(s_mid, TAU * k / 4)
        if sum((f.normal.dot(out_dir) for f in bm.faces)) < 0:
            bmesh.ops.reverse_faces(bm, faces=bm.faces)
        bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=2e-5)
        bm.to_mesh(me); bm.free()
        me.materials.clear(); me.materials.append(
            bpy.data.materials.get("Ngua_Chu_Bac") or material("Ngua_Chu_Bac", (0.90, 0.88, 0.80), 0.25, 1.0))
        ob = bpy.data.objects.new(f"ChupBac_Chu_{k + 1}", me); col.objects.link(ob)

    dong = material("Ngua_Num_Dong", (0.42, 0.26, 0.09), 0.32, 1.0)
    base = HAT.rz(0.035, 0.0036 + 0.0032)
    z = base[1] - 0.001
    lathe("Num", [(0.0001, z + 0.036), (0.0030, z + 0.029), (0.0068, z + 0.019), (0.0070, z + 0.013),
                  (0.0036, z + 0.008), (0.0058, z + 0.005), (0.0095, z + 0.003), (base[0] + 0.001, z - 0.001)],
          dong, col, 32)


# ---------------------------------------------------------------- dựng
def build(col):
    lc, lh = leaf_maps()
    la = material("Ngua_La_Ke", tex=image("ngua_la_color", lc), normal=normal_from_height("ngua_la_normal", lh, 2.0), rough=0.44)
    mc, mh = lattice_maps()
    me_ = material("Ngua_Me_Suon", tex=image("ngua_me_color", mc), normal=normal_from_height("ngua_me_normal", mh, 2.0), rough=0.6)
    nan = material("Ngua_Nan_Giang", (0.72, 0.56, 0.28), 0.45)
    vanh = material("Ngua_Vanh", (0.60, 0.43, 0.17), 0.45)
    chi_xanh = material("Ngua_Chi_Xanh", (0.02, 0.22, 0.07), 0.5)
    chi = material("Ngua_Chi_Nga", (0.86, 0.78, 0.55), 0.4)

    shell("ThanLa", HAT, 0.0012, la, col, ns=36, nt=192)
    shell("MeSuon", HAT, -0.0008, me_, col, inward=True, ns=36, nt=192)

    nans = [tube("n", [HAT.pt(s, TAU * k / 96, -0.0013) for s in np.linspace(0.14 + 0.1 * (k % 2), 0.985, 14)],
                 0.00035, nan, col, 3) for k in range(96)]
    join(nans, "NanDoc")
    xien = [tube("x", [HAT.pt(s, TAU * k / 36 + d * 1.6 * (s - 0.2), -0.0013 - 0.00015 * (d > 0))
                       for s in np.linspace(0.2, 0.985, 22)], 0.00032, nan, col, 3)
            for k in range(36) for d in (1, -1)]
    join(xien, "NanXien")

    for i, (s, r) in enumerate(((0.27, 0.0011), (0.45, 0.0015), (0.755, 0.0019))):
        tube(f"VanhLon_{i + 1}", ring_pts(HAT, s, -0.0034), r, vanh, col, 8, closed=True)
        if i:                                                   # đoạn quấn chỉ xanh
            seg = []
            for a0 in (0.6, 2.7, 4.8):
                seg.append(tube("q", helix_arc(s, -0.0034, r + 0.0002, a0, a0 + 0.55 + 0.1 * i), 0.00045, chi_xanh, col, 4))
            join(seg, f"QuanChi_{i + 1}")
    # vành ngoài dày, quấn viền
    band = np.zeros((64, 512, 3)) + (0.90, 0.82, 0.58)
    yy, xx = np.mgrid[0:64, 0:512]
    band[((xx // 8 + yy // 8) % 2 == 0)] *= 0.82
    band[(yy % 32 < 4)] = (0.18, 0.40, 0.20)
    vien = material("Ngua_Vien_Vanh", tex=image("ngua_vien", band), normal=normal_from_height("ngua_vien_normal", band[..., 0], 2.0), rough=0.5)
    tube("VanhNgoai", ring_pts(HAT, 1.0, -0.0012, 256), 0.0052, vien, col, 12, closed=True, urep=14)
    tube("VienChi", helix(HAT, 1.0, -0.0012, 0.0055, 150), 0.0004, chi, col, 3, closed=True)
    tube("VienTrong", ring_pts(HAT, 0.962, -0.0028), 0.0016, chi, col, 8, closed=True)
    stitches("ChiKhau", HAT, [(s, TAU * (k + 0.5) / int(TAU * HAT.R * s / 0.007), 0.00135, math.pi / 2)
                             for s in (0.755, 0.962) for k in range(int(TAU * HAT.R * s / 0.007))], chi, col, 0.0036, 0.0003)

    # đỉnh trong: vòng chỉ màu + đĩa kim loại
    cr = crown_maps()
    crown = material("Ngua_Vong_Dinh", tex=image("ngua_vong_dinh", cr, fmt="PNG"), alpha=True, rough=0.55)
    shell("VongDinh", HAT, -0.0021, crown, col, inward=True, s0=0.012, s1=0.235, ns=24)
    disc = [HAT.rz(s, -0.0036) for s in (0.082, 0.078, 0.05, 0.02)]
    P = [[Vector((r * math.cos(TAU * j / 48), r * math.sin(TAU * j / 48), z)) for j in range(49)] for r, z in disc]
    grid("DiaDinh", P, lambda i, j: (j / 48, i / 3),
         material("Ngua_Dia_KimLoai", (0.30, 0.27, 0.22), 0.45, 1.0), col, flip=True)

    theu(col)
    chup(col)
    quai(col)
    return col


def helix_arc(s, off, rad, a0, a1, pitch=0.0016):
    n = int((a1 - a0) * HAT.R * s / pitch) * 8
    out = []
    for k in range(n + 1):
        th = a0 + (a1 - a0) * k / n
        a = TAU * k / 8
        c = HAT.pt(s, th, off)
        out.append(c + Vector((math.cos(th), math.sin(th), 0)) * math.cos(a) * rad + Vector((0, 0, math.sin(a) * rad)))
    return out


def theu(col):
    def mat(name, draw, cells):
        t, n = stitched(name, draw, cells)
        return material(name, tex=t, normal=n, alpha=True, rough=0.5)
    long_ = mat("ngua_theu_long", dragon, 84)
    phung = mat("ngua_theu_phung", phoenix, 84)
    qua = mat("ngua_theu_qua", fruit, 48)
    hoa1 = mat("ngua_theu_hoa_hong", lambda c: flower(c, PINK, GREEN), 18)
    hoa2 = mat("ngua_theu_hoa_xanh", lambda c: flower(c, GREEN, RED), 18)
    for k in range(4):
        th = TAU * (k + 0.5) / 4
        patch(f"Theu_{'Long' if k % 2 == 0 else 'Phung'}_{k + 1}", th, 0.600, 0.128, 0.080,
              long_ if k % 2 == 0 else phung, col)
        patch(f"Theu_Qua_{k + 1}", TAU * k / 4, 0.585, 0.052, 0.048, qua, col)
        patch(f"Theu_HoaNho_{k + 1}", TAU * (k + 0.5) / 4, 0.375, 0.022, 0.019, hoa2, col)
    for k in range(8):
        patch(f"Theu_Hoa_{k + 1}", TAU * k / 8 + 0.12, 0.855, 0.024, 0.022, hoa1 if k % 2 else hoa2, col)


def quai(col):
    """quai vải đen bản rộng, đầu bọc tím (bvh2)"""
    bc, bn = fabric_maps("ngua_vai_den", (0.045, 0.040, 0.050))
    den = material("Ngua_Quai_Den", tex=bc, normal=bn, rough=0.75, nstrength=0.6)
    tc, tn = fabric_maps("ngua_vai_tim", (0.30, 0.10, 0.40))
    tim = material("Ngua_Quai_Tim", tex=tc, normal=tn, rough=0.55, nstrength=0.6)
    r, z = HAT.rz(S_QUAI, -0.0075)
    path = catmull([(r, 0, z), (r - 0.014, -0.004, 0.035), (0.112, -0.024, -0.052), (0.060, -0.050, -0.100),
                    (0, -0.058, -0.116), (-0.060, -0.050, -0.100), (-0.112, -0.024, -0.052),
                    (-r + 0.014, -0.004, 0.035), (-r, 0, z)], 10)
    w = lambda t: 0.014 + 0.024 * min(min(t, 1 - t) / 0.12, 1)
    ribbon("Quai", path, lambda t: Vector((0, 1, 0.3)), w, 0.0022, den, col)
    n = len(path) - 1
    for name, seg in (("DauQuai_P", path[0:6]), ("DauQuai_T", path[n - 5:n + 1])):
        base = 0 if name.endswith("P") else (n - 5) / n
        ribbon(name, seg, lambda t: Vector((0, 1, 0.3)), lambda t, b=base: w(b + t * 5 / n) * 1.08, 0.0042, tim, col)


def quai_names():
    return ("Quai", "DauQuai_P", "DauQuai_T")


if __name__ == "__main__":
    new_scene()
    model = collection("Non_Ngua_Phu_Gia")
    build(model)
    check(list(model.objects), HAT, quai_names())
    export_glb(model, os.path.join(EXP, "non-ngua-phu-gia.glb"))
    if "--no-render" not in sys.argv:
        stage = collection("Trung_Bay")
        museum(stage, lift=LIFT)
        for o in model.objects:
            o.location.z += LIFT
        view_set("ngua", model, stage, HAT, LIFT,
                 ((-0.16, -0.40, LIFT + 0.40), (-0.02, -0.04, LIFT + 0.15)))
