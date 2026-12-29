import bpy, os, math
src='/workspace/Qing_Imperial_Palace/gardens/yuanmingyuan/yuanmingyuan_refined.blend'
bpy.ops.wm.open_mainfile(filepath=src)
sc=bpy.context.scene
sc.render.resolution_percentage=65
sc.render.image_settings.file_format='PNG'
out='/workspace/Qing_Imperial_Palace/refine/cont2/labeltest'
os.makedirs(out, exist_ok=True)
lab=bpy.data.objects['Label_长春园']
cam=bpy.data.objects['Cam_YM_05_Qichunyuan']
sc.camera=cam
# upright, facing camera roughly: rotate X by 90 deg so text stands
lab.rotation_euler[0]=math.radians(90)
lab.location.z=1.4
sc.render.filepath=os.path.join(out,'upright.png')
bpy.ops.render.render(write_still=True)
print('upright done', tuple(lab.location), tuple(lab.rotation_euler))
