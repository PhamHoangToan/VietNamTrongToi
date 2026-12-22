"""Render a straight-on front elevation preview.

  /Applications/Blender.app/Contents/MacOS/Blender --background \
      blender/ART-01_Dong_Son_Drum.blend --python blender/render_preview_front.py
"""
import bpy, sys
from pathlib import Path
from mathutils import Vector

OUT = Path(__file__).resolve().parent.parent / "exports" / "dong-son-drum_preview_front.png"
OUT.parent.mkdir(parents=True, exist_ok=True)

scn = bpy.context.scene

p = bpy.data.objects.get("Drum_Body_Patina_Overlay")
if p:
    p.hide_render = True
    p.hide_viewport = True

# Front elevation: camera along -Y axis, level with drum mid-height
cam = bpy.data.objects.get("Camera")
if cam:
    cam.location = (0.0, -2.0, -0.22)
    direction = Vector((0.0, 0.0, -0.22)) - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 50  # pulled back → full drum fits with margin

# Shift key light so it still rakes the shoulder from above-right
key = bpy.data.objects.get("Light_Key")
if key:
    key.location = (0.7, -0.9, 0.9)
    key.rotation_euler = (Vector((0, 0, -0.2)) - key.location).to_track_quat(
        "-Z", "Y").to_euler()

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

print(f"[render-front] engine={scn.render.engine} device={scn.cycles.device} "
      f"gpu={enabled}")
print(f"[render-front] -> {OUT}")
bpy.ops.render.render(write_still=True)

ok = OUT.exists() and OUT.stat().st_size > 0
print(f"[render-front] exists={ok} size={OUT.stat().st_size if ok else 0} bytes")
sys.exit(0 if ok else 2)
