import bpy, os, math
src='/workspace/Qing_Imperial_Palace/gardens/yuanmingyuan/yuanmingyuan_refined.blend'
assert src.endswith('_refined.blend')
bpy.ops.wm.open_mainfile(filepath=src)
lab=bpy.data.objects['Label_长春园']
print('BEFORE', tuple(round(v,3) for v in lab.location), tuple(round(v,3) for v in lab.rotation_euler))
lab.rotation_euler[0]=math.radians(90)
lab.location.z=1.4
bpy.ops.wm.save_mainfile(filepath=src)
print('SAVED', tuple(round(v,3) for v in lab.location), tuple(round(v,3) for v in lab.rotation_euler))
sc=bpy.context.scene
sc.render.resolution_percentage=65
sc.render.image_settings.file_format='PNG'
outdir='/workspace/Qing_Imperial_Palace/gardens/yuanmingyuan/stills_refined'
for c in sorted([o for o in bpy.data.objects if o.type=='CAMERA'], key=lambda o:o.name):
    sc.camera=c
    sc.render.filepath=os.path.join(outdir, c.name+'.png')
    bpy.ops.render.render(write_still=True)
    print('WROTE', c.name, flush=True)
