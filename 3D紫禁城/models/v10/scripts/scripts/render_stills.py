import bpy
import os

BLEND_PATH = "/workspace/Qing_Imperial_Palace/scene/forbidden_city_full.blend"
OUT_DIR = "/workspace/Qing_Imperial_Palace/stills"
os.makedirs(OUT_DIR, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=BLEND_PATH)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.eevee.taa_render_samples = 16
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080

cams = sorted([o for o in bpy.data.objects if o.type == "CAMERA" and o.name.startswith("Cam_")], key=lambda o: o.name)
bounce = bpy.data.objects.get("CourtyardBounce")
skyfill = bpy.data.objects.get("SkyFill")
sun = bpy.data.objects.get("MorningSun")

for cam in cams:
    scene.camera = cam
    if "Interior" in cam.name:
        scene.view_settings.exposure = -1.75
        if bounce: bounce.data.energy = 0.0
        if skyfill: skyfill.data.energy = 0.0
        if sun: sun.data.energy = 3.5
    else:
        scene.view_settings.exposure = -1.65
        if bounce: bounce.data.energy = 1.9
        if skyfill: skyfill.data.energy = 1.2
        if sun: sun.data.energy = 11.5
    out_path = os.path.join(OUT_DIR, f"{cam.name}.png")
    scene.render.filepath = out_path
    print(f"Rendering {cam.name} -> {out_path}")
    bpy.ops.render.render(write_still=True)

print("ALL_STILLS_DONE")
