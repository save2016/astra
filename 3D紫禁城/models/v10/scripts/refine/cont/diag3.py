import bpy, sys
args=sys.argv[sys.argv.index('--')+1:]
mode=args[0]; cam=args[1] if len(args)>1 else 'Cam_SB_01_Beijing_Aerial'
bpy.ops.wm.open_mainfile(filepath='/workspace/Qing_Imperial_Palace/surroundings/jingshan_huangcheng_beijing/jingshan_huangcheng_beijing_refined.blend')
sc=bpy.context.scene
c=bpy.data.objects[cam].data
if mode.startswith('clip'):
    c.clip_start=float(mode[4:])
elif mode.startswith('far'):
    c.clip_end=float(mode[3:])
print('clip', c.clip_start, c.clip_end)
sc.camera=bpy.data.objects[cam]
sc.render.resolution_percentage=50
sc.render.filepath=f'/workspace/Qing_Imperial_Palace/refine/cont/d3_{mode}_{cam[-8:]}.png'
bpy.ops.render.render(write_still=True)
print('WROTE', mode)
