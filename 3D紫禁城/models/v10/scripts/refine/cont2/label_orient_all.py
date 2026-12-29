import bpy, os, math
src='/workspace/Qing_Imperial_Palace/gardens/yuanmingyuan/yuanmingyuan_refined.blend'
bpy.ops.wm.open_mainfile(filepath=src)
sc=bpy.context.scene
sc.render.resolution_percentage=65
sc.render.image_settings.file_format='PNG'
out='/workspace/Qing_Imperial_Palace/refine/cont2/labeltest/upright_all'
os.makedirs(out, exist_ok=True)
lab=bpy.data.objects['Label_长春园']
lab.rotation_euler[0]=math.radians(90)
lab.location.z=1.4
for c in sorted([o for o in bpy.data.objects if o.type=='CAMERA'], key=lambda o:o.name):
    sc.camera=c
    sc.render.filepath=os.path.join(out, c.name+'.png')
    bpy.ops.render.render(write_still=True)
    print('WROTE', c.name, flush=True)
