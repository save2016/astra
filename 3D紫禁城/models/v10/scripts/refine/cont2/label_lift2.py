import bpy, os
bpy.ops.wm.open_mainfile(filepath='/workspace/Qing_Imperial_Palace/gardens/yuanmingyuan/yuanmingyuan_refined.blend')
sc=bpy.context.scene
sc.render.resolution_percentage=65
sc.render.image_settings.file_format='PNG'
sc.camera=bpy.data.objects['Cam_YM_05_Qichunyuan']
out='/workspace/Qing_Imperial_Palace/refine/cont2/labeltest'
lab=bpy.data.objects['Label_长春园']
print('before loc', tuple(lab.location), 'dims', tuple(lab.dimensions))
# water under label
dg=bpy.context.evaluated_depsgraph_get()
hit, loc, nor, idx, obj, mat = sc.ray_cast(dg, (lab.location.x, lab.location.y, 20), (0,0,-1))
print('down hit', obj.name if obj else None, tuple(round(v,3) for v in loc) if hit else None)
lab.location.z = 1.2
print('after loc', tuple(lab.location))
sc.render.filepath=os.path.join(out,'lift12.png')
bpy.ops.render.render(write_still=True)
# also check fuhai label z
for n in ['Label_福海','Label_圆明园','Label_绮春园','Label_长春园']:
    o=bpy.data.objects[n]
    print(n, 'zloc', round(o.location.z,3), 'size', round(o.data.size,3), 'extrude', round(o.data.extrude,3))
