"""Render preview stills of ART-02_Ao_Dai.blend — one PNG per camera.

  /Applications/Blender.app/Contents/MacOS/Blender --background \
      blender/ART-02_Ao_Dai.blend --python blender/render_preview.py
"""
import bpy, sys
from pathlib import Path
from mathutils import Vector

EXPORTS = Path(__file__).resolve().parent.parent / "exports"
EXPORTS.mkdir(parents=True, exist_ok=True)

# (camera_object_name, output_filename)
CAMERAS = [
    ("Camera_ThreeQuarter", "vietnamese-ao-dai_preview.png"),
    ("Camera_Front",        "vietnamese-ao-dai_front.png"),
    ("Camera_Side",         "vietnamese-ao-dai_side.png"),
]

scn = bpy.context.scene

# Cycles + Metal GPU (Apple Silicon)
scn.render.engine = "CYCLES"
scn.cycles.samples = 128
scn.cycles.use_denoising = True

prefs = bpy.context.preferences
cprefs = prefs.addons["cycles"].preferences
try:
    cprefs.compute_device_type = "METAL"
except TypeError:
    pass
try:
    cprefs.get_devices()
except AttributeError:
    try:
        cprefs.refresh_devices()
    except Exception:
        pass
enabled = []
for d in cprefs.devices:
    if d.type in {"METAL", "GPU"}:
        d.use = True
        enabled.append(d.name)
    else:
        d.use = False
scn.cycles.device = "GPU" if enabled else "CPU"

scn.render.resolution_x = 1600
scn.render.resolution_y = 2000
scn.render.resolution_percentage = 100
scn.render.film_transparent = False
scn.render.image_settings.file_format = "PNG"
scn.render.image_settings.color_mode = "RGB"

# Standard transform preserves saturated silk colour better than AgX, which
# compresses the crimson down to pink. AgX is still great for neutral tones.
scn.view_settings.view_transform = "Standard"
scn.view_settings.look = "None"
scn.view_settings.exposure = -0.8

print(f"[render] engine={scn.render.engine} device={scn.cycles.device} "
      f"gpu={enabled} samples={scn.cycles.samples}")

all_ok = True
for cam_name, filename in CAMERAS:
    cam = bpy.data.objects.get(cam_name)
    if cam is None:
        print(f"[render] missing camera {cam_name}, skipping")
        all_ok = False
        continue
    scn.camera = cam
    out = EXPORTS / filename
    scn.render.filepath = str(out)
    print(f"[render] {cam_name} -> {out}")
    bpy.ops.render.render(write_still=True)
    ok = out.exists() and out.stat().st_size > 0
    print(f"[render] {cam_name} exists={ok} size={out.stat().st_size if ok else 0} bytes")
    all_ok = all_ok and ok

sys.exit(0 if all_ok else 2)
