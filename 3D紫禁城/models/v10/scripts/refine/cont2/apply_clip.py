import bpy, sys, os
args=sys.argv[sys.argv.index('--')+1:]
src, outdir, camname = args[0], args[1], args[2]
assert src.endswith('_refined.blend'), src
os.makedirs(outdir, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=src)
sc=bpy.context.scene
cam=bpy.data.objects[camname]
print('BEFORE', camname, cam.data.clip_start)
cam.data.clip_start=10.0
bpy.ops.wm.save_mainfile(filepath=src)
print('SAVED', src, camname, cam.data.clip_start)
sc.render.resolution_percentage=65
sc.render.image_settings.file_format='PNG'
for c in sorted([o for o in bpy.data.objects if o.type=='CAMERA'], key=lambda o:o.name):
    sc.camera=c
    sc.render.filepath=os.path.join(outdir, c.name+'.png')
    bpy.ops.render.render(write_still=True)
    print('WROTE', c.name, 'clip', c.data.clip_start, flush=True)
