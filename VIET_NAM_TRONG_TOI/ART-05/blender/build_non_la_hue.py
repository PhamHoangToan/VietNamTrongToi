"""ART-05 A: nón bài thơ Huế (16 vành, hai lớp lá, hình sen + cầu Trường Tiền kẹp giữa).
Tham chiếu: references/hue (kp2, tg1, wm_making). Kích thước là ước lượng từ ảnh.
Chạy:  blender -b --factory-startup --python blender/build_non_la_hue.py [-- --no-render]
"""
import math, os, sys
import numpy as np
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from common import *

HAT = Hat(R=0.205, H=0.19, bulge=0.006)
LIFT = 0.20
N_VANH = 16
N_LA = 48           # mảng lá quanh nón
S_QUAI = 0.613        # trùng vành thứ 10


def leaf_maps():
    h, w = 1024, 2048
    u = np.linspace(0, 1, w, endpoint=False)
    leaf = (u * N_LA).astype(int)
    local = u * N_LA - leaf
    tone = RNG.uniform(-1, 1, N_LA)[leaf]
    veins = vnoise(h, w, 6, 900) - 0.5                 # gân dọc mảnh
    fine = vnoise(h, w, 40, 1024) - 0.5
    blotch = vnoise(h, w, 9, 24) - 0.5
    mid = np.exp(-((local - 0.5) / 0.018) ** 2)        # gân giữa
    edge = np.exp(-(local / 0.035) ** 2) + np.exp(-((1 - local) / 0.035) ** 2)
    k = 1 + 0.035 * tone[None, :] + 0.065 * veins + 0.03 * fine + 0.04 * blotch - 0.07 * edge[None, :] + 0.03 * mid[None, :]
    warm = np.clip(vnoise(h, w, 5, 30) - 0.45, 0, 1)[..., None]
    col = (np.array((0.935, 0.895, 0.745)) * (1 - warm) + np.array((0.89, 0.81, 0.59)) * warm) * k[..., None]
    height = veins * 0.8 + fine * 0.4 + mid[None, :] * 0.8
    return col, height


def lotus(c):
    g, k = (1, 1, 1), (0, 0, 0)
    # lá sen mép lượn sóng, lệch một bên
    leaf = [(-0.28 + (0.66 + 0.04 * math.sin(9 * a)) * math.cos(a), -0.62 + (0.25 + 0.025 * math.sin(9 * a)) * math.sin(a))
            for a in np.linspace(0, math.tau, 60)]
    c.poly(leaf, g)
    for a in np.linspace(0, math.tau, 11):
        c.line([(-0.28, -0.6), (-0.28 + 0.58 * math.cos(a), -0.62 + 0.2 * math.sin(a))], 0.018, k)
    c.line([(0.12, -0.95), (0.2, -0.5), (0.12, -0.18)], 0.055, g)          # cuống hoa
    c.line([(0.3, -0.95), (0.55, -0.4), (0.68, 0.02)], 0.04, g)            # cuống nụ
    c.poly([(0.68, -0.02), (0.55, 0.2), (0.70, 0.52), (0.84, 0.2)], g)      # nụ
    for ang, ln in ((0, 1.02), (.45, .92), (-.45, .92), (.9, .78), (-.9, .78), (1.35, .62), (-1.35, .62)):
        dx, dy = math.sin(ang), math.cos(ang)
        x0, y0 = 0.08, -0.16
        px, py = dy * 0.17, -dx * 0.17
        pts = [(x0, y0), (x0 + dx * ln * .5 + px, y0 + dy * ln * .5 + py), (x0 + dx * ln, y0 + dy * ln),
               (x0 + dx * ln * .5 - px, y0 + dy * ln * .5 - py)]
        c.poly(pts, g)
        c.line(pts + [pts[0]], 0.026, k)


def bridge(c):
    """cầu Trường Tiền: 6 nhịp vòm, thanh treo, trụ, sóng nước"""
    g = (1, 1, 1)
    c.line([(-.96, -.1), (.96, -.1)], 0.06, g)
    for k in range(6):
        x0 = -0.93 + k * 0.31
        arc = [(x0 + 0.31 * t, -0.1 + 0.34 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 16)]
        c.line(arc, 0.035, g)
        for t in (0.2, 0.35, 0.5, 0.65, 0.8):
            c.line([(x0 + .31 * t, -.1), (x0 + .31 * t, -.1 + .34 * math.sin(math.pi * t))], 0.012, g)
        c.line([(x0, -.1), (x0, -.36)], 0.05, g)
    c.line([(.93, -.1), (.93, -.36)], 0.05, g)
    for row, y in enumerate((-.45, -.56)):
        c.line([(-.9 + 0.09 * row + 0.06 * i, y + 0.025 * math.sin(i * 1.3)) for i in range(29)], 0.014, g)


def motif_mask(w=2048, h=1024):
    """mask trong toạ độ (u, v=s) sao cho hình không méo khi trải lên nón"""
    stamps = []
    for draw, u0, s0, wid, hei in ((lotus, 0.25, 0.70, 0.19, 0.13), (bridge, 0.75, 0.72, 0.22, 0.11),
                                   (lotus, 0.00, 0.74, 0.09, 0.07), (lotus, 0.50, 0.74, 0.09, 0.07)):
        c = Canvas(768, 512); draw(c)
        stamps.append((c.a[..., 0] * c.a[..., 3], u0, s0, wid, hei))
    u = np.linspace(0, 1, w, endpoint=False)[None, :]
    s = np.linspace(0, 1, h)[:, None]
    out = np.zeros((h, w), np.float32)
    for img, u0, s0, wid, hei in stamps:
        du = (u - u0 + 0.5) % 1 - 0.5
        x = du * TAU * HAT.R * s / (wid / 2)              # cung dài thật
        y = (s0 - s) * HAT.slant / (hei / 2) * np.ones((1, w))
        inside = (np.abs(x) < 1) & (np.abs(y) < 1)
        ih, iw = img.shape
        out[inside] = np.maximum(out[inside], img[((y[inside] + 1) / 2 * (ih - 1)).astype(int),
                                                  ((x[inside] + 1) / 2 * (iw - 1)).astype(int)])
    return out


def build(col):
    colr, height = leaf_maps()
    mask = motif_mask()
    n_leaf = normal_from_height("hue_la_normal", height, 2.2)
    # soi thường: hình chỉ phảng phất qua lá
    t_out = image("hue_la_ngoai", colr * (1 - 0.035 * mask[..., None]))
    t_in = image("hue_la_trong", colr * np.array((0.95, 0.93, 0.89)) * (1 - 0.08 * mask[..., None]))
    paper = np.zeros((*mask.shape, 4), np.float32)
    paper[..., :3] = (0.42, 0.24, 0.45); paper[..., 3] = mask
    t_paper = image("hue_hoa_tiet", paper[::2, ::2], fmt="PNG")
    # ảnh "soi nắng" để web/render bật lên: ánh ấm, hình và vành in bóng
    s = np.linspace(0, 1, 1024)[:, None]
    ribs = sum(np.exp(-((s - k) / 0.0022) ** 2) for k in vanh_s())
    glow = (0.55 + 0.9 * (colr - colr.mean((0, 1)))) * np.array((1.55, 1.05, 0.55))
    image("hue_soi_nang", glow * (1 - 0.62 * mask[..., None]) * (1 - 0.45 * np.clip(ribs, 0, 1))[..., None])

    la_out = material("Hue_La_Ngoai", tex=t_out, normal=n_leaf, rough=0.46)
    la_in = material("Hue_La_Trong", tex=t_in, normal=n_leaf, rough=0.62)
    hoa = material("Hue_Hoa_Tiet", tex=t_paper, alpha=True, rough=0.8)
    tre = material("Hue_Vanh_Tre", (0.36, 0.22, 0.085), 0.5)
    chi = material("Hue_Chi_Cuoc", (0.93, 0.90, 0.80), 0.25)
    silk_c, silk_n = fabric_maps("hue_lua_tim", (0.55, 0.25, 0.66))
    lua = material("Hue_Quai_Lua", tex=silk_c, normal=silk_n, rough=0.38, nstrength=0.4)

    shell("LaNgoai", HAT, 0.0007, la_out, col, strips=N_LA, step=0.0004, ns=34, nt=192)
    shell("HoaTiet", HAT, 0.0, hoa, col, ns=20, nt=144, s1=0.995)
    shell("LaTrong", HAT, -0.0007, la_in, col, inward=True, ns=30, nt=160)

    for i, s in enumerate(vanh_s()):
        tube(f"Vanh_{i + 1:02d}", ring_pts(HAT, s, -0.0019, 96 if s > 0.4 else 64), 0.00095, tre, col, 5, closed=True)
    tube("VanhNgoai", ring_pts(HAT, 1.0, -0.0004, 144), 0.0027, tre, col, 8, closed=True)
    tube("ChiVanhNgoai", helix(HAT, 1.0, -0.0004, 0.00305, 180, 6), 0.00032, chi, col, 3, closed=True)

    out_items, in_items = [], []
    for s in vanh_s():
        n = max(int(TAU * HAT.R * s / 0.0105), 10)
        for k in range(n):
            th = TAU * (k + RNG.uniform(-.12, .12)) / n
            out_items.append((s, th, 0.00135, 0.25))
            if k % 2 == 0:
                in_items.append((s, th, -0.0030, 0.0))
    stitches("ChiKhau_Ngoai", HAT, out_items, chi, col, 0.0032, 0.00028)
    stitches("ChiKhau_Trong", HAT, in_items, chi, col, 0.0030, 0.00030)

    top = HAT.rz(0.035, 0.0012)
    lathe("Chop", [(0.0001, HAT.H + 0.0095), (0.0022, HAT.H + 0.005), (top[0], top[1])],
          material("Hue_Chop_La", (0.66, 0.57, 0.35), 0.55), col, 24)
    for i, s in enumerate((0.045, 0.062)):
        tube(f"ChiChop_{i}", ring_pts(HAT, s, 0.0016, 48), 0.00055, chi, col, 5, closed=True)

    quai(col, lua)
    return col


def vanh_s():
    return [0.075 + (0.972 - 0.075) * k / (N_VANH - 1) for k in range(N_VANH)]


def quai(col, lua):
    """dải lụa buộc vào vành ở hai bên, võng xuống dưới vành, lệch ra trước"""
    r, z = HAT.rz(S_QUAI, -0.0056)
    path = catmull([(r, 0, z), (r - 0.012, -0.004, 0.035), (0.105, -0.022, -0.055), (0.055, -0.045, -0.108),
                    (0, -0.052, -0.125), (-0.055, -0.045, -0.108), (-0.105, -0.022, -0.055),
                    (-r + 0.012, -0.004, 0.035), (-r, 0, z)], 10)
    # bản rộng xoè ở đáy, chụm lại ở nút
    ribbon("Quai", path, lambda t: Vector((0, 1, 0.25)), lambda t: 0.006 + 0.022 * math.sin(math.pi * t) ** 0.35,
           0.0011, lua, col)
    for side, name in ((1, "NutQuai_P"), (-1, "NutQuai_T")):
        cr, cz = HAT.rz(S_QUAI, -0.0056)
        c = Vector((side * cr, 0, cz))
        a = Vector((side * HAT.R, 0, -HAT.H)).normalized()       # theo biên dạng
        n = Vector((side * HAT.H, 0, HAT.R)).normalized()
        loop = [c + a * math.cos(TAU * k / 24) * 0.0034 + n * math.sin(TAU * k / 24) * 0.0030 for k in range(24)]
        tube(name, loop, 0.0016, lua, col, 7, closed=True)


def quai_names():
    return ("Quai", "NutQuai_P", "NutQuai_T")


def backlit_shot():
    """ảnh soi nắng: thay tạm vật liệu hai lớp lá bằng ảnh phát sáng"""
    glow = material("Hue_SoiNang_Preview", emit=bpy.data.images["hue_soi_nang"], rough=1)
    saved = {n: bpy.data.objects[n].data.materials[0] for n in ("LaNgoai", "LaTrong")}
    for n in saved:
        bpy.data.objects[n].data.materials[0] = glow
    bg = bpy.context.scene.world.node_tree.nodes["Background"].inputs["Strength"]
    keys = [o for o in bpy.context.scene.collection.all_objects if o.type == "LIGHT"]
    old = bg.default_value
    bg.default_value = 0.06
    for o in keys:
        o.hide_render = True
    shot(f"{EXP}/hue-6-soinang.png", (-0.55, -1.05, LIFT + 0.42), (0, 0, LIFT + 0.07), 85)
    shot(f"{EXP}/hue-7-soinang-sen.png", (0.0, 1.17, LIFT + 0.42), (0, 0, LIFT + 0.07), 85)
    bg.default_value = old
    for o in keys:
        o.hide_render = False
    for n, m in saved.items():
        bpy.data.objects[n].data.materials[0] = m


if __name__ == "__main__":
    new_scene()
    model = collection("Non_La_Hue")
    build(model)
    check(list(model.objects), HAT, quai_names())
    export_glb(model, os.path.join(EXP, "non-la-hue.glb"))
    if "--no-render" not in sys.argv:
        stage = collection("Trung_Bay")
        museum(stage, lift=LIFT)
        for o in model.objects:
            o.location.z += LIFT
        view_set("hue", model, stage, HAT, LIFT,
                 ((-0.17, -0.44, LIFT + 0.17), (-0.05, -0.19, LIFT + 0.028)))
        backlit_shot()
