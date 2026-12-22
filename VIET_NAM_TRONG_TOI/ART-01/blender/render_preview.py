"""Render a preview still of ART-01_Dong_Son_Drum.blend.

  /Applications/Blender.app/Contents/MacOS/Blender --background \
      blender/ART-01_Dong_Son_Drum.blend --python blender/render_preview.py
"""
import bpy, sys, math
from pathlib import Path
from mathutils import Vector

OUT = Path(__file__).resolve().parent.parent / "exports" / "dong-son-drum_preview.png"
OUT.parent.mkdir(parents=True, exist_ok=True)

scn = bpy.context.scene

# --- Fix 1: hide patina shell overlay from this render ---------------------
patina = bpy.data.objects.get("Drum_Body_Patina_Overlay")
if patina is not None:
    patina.hide_render = True
    patina.hide_viewport = True

# --- Fix 2: reframe camera so the whole drum fits with headroom ------------
cam = bpy.data.objects.get("Camera")
if cam is not None:
    cam.location = (0.95, -1.05, 0.05)
    target = Vector((0.0, 0.0, -0.22))
    direction = target - cam.location
    cam.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 60

# Also nudge the key light up so the new angle stays lit well.
key = bpy.data.objects.get("Light_Key")
if key is not None:
    key.location = (0.75, -0.9, 1.1)
    key.rotation_euler = (Vector((0, 0, -0.2)) - key.location).to_track_quat(
        "-Z", "Y").to_euler()

# --- Fix 3: Cycles + Metal GPU (Apple Silicon) -----------------------------
scn.render.engine = "CYCLES"
scn.cycles.samples = 128
scn.cycles.use_denoising = True

prefs = bpy.context.preferences
cprefs = prefs.addons["cycles"].preferences
try:
    cprefs.compute_device_type = "METAL"
except TypeError:
    pass
# refresh and enable every Metal/GPU device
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
        d.use = False  # keep CPU off to force GPU
scn.cycles.device = "GPU" if enabled else "CPU"

# Resolution + colour management
scn.render.resolution_x = 1600
scn.render.resolution_y = 1200
scn.render.resolution_percentage = 100
scn.render.film_transparent = False
scn.render.image_settings.file_format = "PNG"
scn.render.image_settings.color_mode = "RGB"
scn.render.filepath = str(OUT)

try:
    scn.view_settings.view_transform = "AgX"
except Exception:
    pass
scn.view_settings.look = "None"
scn.view_settings.exposure = 0.3

print(f"[render] engine={scn.render.engine} device={scn.cycles.device} "
      f"gpu={enabled} samples={scn.cycles.samples}")
print(f"[render] -> {OUT}")
bpy.ops.render.render(write_still=True)

ok = OUT.exists() and OUT.stat().st_size > 0
print(f"[render] exists={ok} size={OUT.stat().st_size if ok else 0} bytes")
sys.exit(0 if ok else 2)
