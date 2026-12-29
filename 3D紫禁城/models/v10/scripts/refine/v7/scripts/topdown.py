
import bpy, sys
args = sys.argv[sys.argv.index("--")+1:]
out = args[0]; cx, cy, scale = float(args[1]), float(args[2]), float(args[3])
sc = bpy.context.scene
cam_data = bpy.data.cameras.new("TopCam")
cam_data.type = 'ORTHO'; cam_data.ortho_scale = scale; cam_data.clip_start = 10; cam_data.clip_end = 5000
cam = bpy.data.objects.new("TopCam", cam_data)
sc.collection.objects.link(cam)
cam.location = (cx, cy, 1500); cam.rotation_euler = (0, 0, 0)
sc.camera = cam
sc.render.resolution_x = 1600; sc.render.resolution_y = 1600; sc.render.resolution_percentage = 100
sc.render.filepath = out
sc.render.image_settings.file_format = 'PNG'
bpy.ops.render.render(write_still=True)
