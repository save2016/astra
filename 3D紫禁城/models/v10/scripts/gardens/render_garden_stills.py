import bpy, os, sys
blend = sys.argv[-2]
out = sys.argv[-1]
os.makedirs(out, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=blend)
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.eevee.taa_render_samples = 16
scene.render.resolution_x = 1920
scene.render.resolution_y = 1080
scene.view_settings.exposure = -1.65
for cam in sorted([o for o in bpy.data.objects if o.type == "CAMERA"], key=lambda o: o.name):
    scene.camera = cam
    scene.render.filepath = os.path.join(out, cam.name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", cam.name)
