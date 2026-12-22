"""Render a 3/4-overhead preview of ART-01_Dong_Son_Drum.blend.

  /Applications/Blender.app/Contents/MacOS/Blender --background \
      blender/ART-01_Dong_Son_Drum.blend --python blender/render_preview_top.py
"""
import bpy, sys
from pathlib import Path
from mathutils import Vector

OUT = Path(__file__).resolve().parent.parent / "exports" / "dong-son-drum_preview_top.png"
OUT.parent.mkdir(parents=True, exist_ok=True)

scn = bpy.context.scene

# Hide shell-dup patina (as in the side preview)
p = bpy.data.objects.get("Drum_Body_Patina_Overlay")
if p:
    p.hide_render = True
    p.hide_viewport = True

# 3/4 overhead camera: higher up, aimed at the tympanum centre
cam = bpy.data.objects.get("Camera")
if cam:
    cam.location = (0.70, -0.75, 0.75)
    direction = Vector((0.0, 0.0, 0.0)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 55

# Lift key light to match
key = bpy.data.objects.get("Light_Key")
if key:
    key.location = (0.55, -0.6, 1.3)
    key.rotation_euler = (Vector((0, 0, 0)) - key.location).to_track_quat(
        "-Z", "Y").to_euler()

# Cycles on Metal GPU
scn.render.engine = "CYCLES"
scn.cycles.samples = 128
scn.cycles.use_denoising = True

cprefs = bpy.context.preferences.addons["cycles"].preferences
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
scn.render.resolution_y = 1200
scn.render.image_settings.file_format = "PNG"
scn.render.image_settings.color_mode = "RGB"
scn.render.filepath = str(OUT)

try:
    scn.view_settings.view_transform = "AgX"
except Exception:
    pass
scn.view_settings.exposure = 0.3

print(f"[render-top] engine={scn.render.engine} device={scn.cycles.device} "
      f"gpu={enabled} samples={scn.cycles.samples}")
print(f"[render-top] -> {OUT}")
bpy.ops.render.render(write_still=True)

ok = OUT.exists() and OUT.stat().st_size > 0
print(f"[render-top] exists={ok} size={OUT.stat().st_size if ok else 0} bytes")
sys.exit(0 if ok else 2)
