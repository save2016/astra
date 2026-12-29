import bpy, os
src='/workspace/Qing_Imperial_Palace/gardens/yuanmingyuan/yuanmingyuan_refined.blend'
bpy.ops.wm.open_mainfile(filepath=src)
sc=bpy.context.scene
sc.render.resolution_percentage=65
sc.render.image_settings.file_format='PNG'
cam=bpy.data.objects['Cam_YM_05_Qichunyuan']
sc.camera=cam
out='/workspace/Qing_Imperial_Palace/refine/cont2/labeltest'
os.makedirs(out, exist_ok=True)
lab=bpy.data.objects['Label_长春园']
print('rot', tuple(round(v,3) for v in lab.rotation_euler), 'scale', tuple(round(v,3) for v in lab.scale), 'extrude', lab.data.extrude)
lab.hide_render=True
sc.render.filepath=os.path.join(out,'hide.png')
bpy.ops.render.render(write_still=True)
lab.hide_render=False
lab.location.z += 0.35
sc.render.filepath=os.path.join(out,'lift.png')
bpy.ops.render.render(write_still=True)
print('done')
